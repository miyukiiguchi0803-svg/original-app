from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from pathlib import Path
import tempfile
import base64
import json

from .models import Product
from .serializers import ProductSerializer
from .services import recommend_outfit
from .tryon_service import get_product_image, generate_virtual_tryon

import base64


class ProductListView(generics.ListAPIView):

    serializer_class = ProductSerializer

    def get_queryset(self):
        queryset = Product.objects.all()

        brand = self.request.query_params.get("brand")
        if brand:
            queryset = queryset.filter(brand__iexact=brand)

        max_price = self.request.query_params.get("max_price")
        if max_price:
            try:
                queryset = queryset.filter(price__lte=int(max_price))
            except ValueError:
                return Product.objects.none()

        season = self.request.query_params.get("season")
        if season:
            queryset = queryset.filter(seasons__contains=[season])

        occasion = self.request.query_params.get("occasion")
        if occasion:
            queryset = queryset.filter(occasions__contains=[occasion])

        return queryset


class OutfitRecommendationView(APIView):

    def post(self, request):

        # 1. ユーザーの入力を取得
        budget = request.data.get("budget")
        user_conditions = request.data.get("user_conditions")

        # 2. 入力チェック
        if budget is None or not user_conditions:
            return Response(
                {
                    "error": "予算と希望条件を入力してください。"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            budget = int(budget)

            if budget <= 0:
                raise ValueError

        except (ValueError, TypeError):
            return Response(
                {
                    "error": "予算は1円以上の整数で入力してください。"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(user_conditions, str):
            return Response(
                {
                    "error": "希望条件は文字列で入力してください。"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # 3. Djangoのデータベースから商品を取得
        products = Product.objects.all()

        # 4. 商品データを辞書形式に変換
        product_data = [
            {
                "product_id": product.product_id,
                "name": product.name,
                "brand": product.brand,
                "category": product.category,
                "price": product.price,
                "colors": product.colors,
                "seasons": product.seasons,
                "occasions": product.occasions,
                "style_tags": product.style_tags,
                "image_url": product.image_url,
                "product_url": product.product_url,
                "image_path": product.image_path,
            }
            for product in products
        ]

        # 5. AIにコーディネートを依頼
        try:
            result = recommend_outfit(
                products=product_data,
                budget=budget,
                user_conditions=user_conditions
            )

        except Exception:
            return Response(
                {
                    "error": "AI推薦の処理中にエラーが発生しました。"
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        # 6. 結果を返す
        return Response(result, status=status.HTTP_200_OK)



class VirtualTryOnView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):

        # 1. 人物画像と商品ID一覧を取得
        person_image = request.FILES.get("person_image")
        product_ids_json = request.data.get("product_ids")

        if not person_image:
            return Response(
                {"error": "人物画像をアップロードしてください。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not product_ids_json:
            return Response(
                {"error": "商品IDを指定してください。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. 商品ID一覧をJSONから読み込む
        try:
            product_ids = json.loads(product_ids_json)
        except (json.JSONDecodeError, TypeError):
            return Response(
                {"error": "商品IDの形式が正しくありません。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(product_ids, list) or not product_ids:
            return Response(
                {"error": "試着する商品を1つ以上指定してください。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not all(isinstance(pid, str) and pid for pid in product_ids):
            return Response(
                {"error": "商品IDの一覧が正しくありません。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 3. 画像形式とサイズを確認
        allowed_types = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
        }

        suffix = allowed_types.get(person_image.content_type)

        if not suffix:
            return Response(
                {"error": "JPEG・PNG・WebP形式の画像を使用してください。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if person_image.size > 10 * 1024 * 1024:
            return Response(
                {"error": "画像サイズは10MB以下にしてください。"},
                status=status.HTTP_400_BAD_REQUEST
            )

        temp_person_path = None

        try:
            # 4. 全商品の画像を取得
            product_items = []

            for product_id in product_ids:
                product, product_path = get_product_image(product_id)

                product_items.append({
                    "path": product_path,
                    "name": product.name,
                    "category": product.category,
                })

            # 5. 人物画像を一時ファイルに保存
            with tempfile.NamedTemporaryFile(
                suffix=suffix,
                delete=False
            ) as temp_file:

                temp_person_path = temp_file.name

                for chunk in person_image.chunks():
                    temp_file.write(chunk)

            # 6. 全商品を使って試着画像を生成
            generated_image = generate_virtual_tryon(
                person_path=Path(temp_person_path),
                product_items=product_items,
            )

            # 7. Base64形式に変換して返す
            encoded_image = base64.b64encode(
                generated_image
            ).decode("utf-8")

            return Response({
                "product_ids": product_ids,
                "product_names": [
                    item["name"] for item in product_items
                ],
                "image": f"data:image/png;base64,{encoded_image}",
            })

        except Product.DoesNotExist:
            return Response(
                {"error": "指定された商品が見つかりません。"},
                status=status.HTTP_404_NOT_FOUND
            )

        except FileNotFoundError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_404_NOT_FOUND
            )

        except Exception as error:
            print(f"Virtual try-on error: {error}")
            return Response(
                {"error": "バーチャル試着画像の生成に失敗しました。"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        finally:
            # 8. 人物画像の一時ファイルを削除
            if temp_person_path:
                Path(temp_person_path).unlink(missing_ok=True)
