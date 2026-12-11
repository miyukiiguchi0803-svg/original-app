
import os

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel
from typing import List

from pathlib import Path


# ==========================================
# 1. 環境変数の読み込み
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ==========================================
# 2. AIの回答形式
# ==========================================

class OutfitItem(BaseModel):
    product_id: str
    reason: str


class OutfitRecommendation(BaseModel):
    outfit_name: str
    items: List[OutfitItem]
    reason: str


# ==========================================
# 3. OpenAI APIの準備
# ==========================================

def get_openai_client():

    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEYが設定されていません。")

    return OpenAI()


# ==========================================
# 4. コーディネート内容の検証
# ==========================================

def validate_outfit(items, products_by_id):

    errors = []
    warnings = []

    product_ids = [item.product_id for item in items]

    # 商品IDの重複チェック
    if len(product_ids) != len(set(product_ids)):
        errors.append("同じ商品が重複して選ばれています。")

    # 商品カテゴリーの確認
    categories = [
        products_by_id[item.product_id]["category"]
        for item in items
    ]

    for category in set(categories):
        if categories.count(category) > 1:
            warnings.append(
                f"{category}の商品が複数選ばれています。"
            )

    # 必要なカテゴリーの確認
    required_categories = {"tops", "bottoms", "shoes"}

    missing_categories = required_categories - set(categories)

    if missing_categories:
        warnings.append(
            f"不足しているカテゴリー：{', '.join(sorted(missing_categories))}"
        )

    return errors, warnings


# ==========================================
# 5. AIコーディネート推薦
# ==========================================

def recommend_outfit(products, budget, user_conditions):

    client = get_openai_client()

    # 商品データをIDで管理
    products_by_id = {
        product["product_id"]: product
        for product in products
    }

    # AIに渡す商品データ
    product_list_text = str(products)

    input_text = f"""
以下は実際に販売されている商品データです。

{product_list_text}

【ユーザーの希望】
{user_conditions}

【予算】
{budget:,}円以内

【指示】
- 商品データに存在する商品IDだけを選んでください。
- 商品名や商品IDを新しく作らないでください。
- 商品同士の色や雰囲気の相性を考えてください。
- 選んだ商品ごとに理由を説明してください。
- コーディネート全体の名前と説明を付けてください。
- 必ず予算以内に収めてください。
"""

    max_retries = 2

    for attempt in range(max_retries + 1):

        response = client.responses.parse(
            model="gpt-6-luna",
            input=[
                {
                    "role": "system",
                    "content": "あなたは日本のファッションに詳しいスタイリストです。"
                },
                {
                    "role": "user",
                    "content": input_text
                }
            ],
            text_format=OutfitRecommendation,
            max_output_tokens=1500
        )

        recommendation = response.output_parsed

        if recommendation is None:
            raise ValueError("AIから回答を取得できませんでした。")

        # 商品IDの存在チェック
        invalid_ids = [
            item.product_id
            for item in recommendation.items
            if item.product_id not in products_by_id
        ]

        if invalid_ids:
            raise ValueError(
                f"存在しない商品IDが含まれています：{invalid_ids}"
            )

        # 重複・カテゴリー検証
        errors, warnings = validate_outfit(
            recommendation.items,
            products_by_id
        )

        if errors:
            raise ValueError("; ".join(errors))

        # 合計金額を計算
        total_price = sum(
            products_by_id[item.product_id]["price"]
            for item in recommendation.items
        )

        # 予算チェック
        if total_price <= budget:

            return {
                "outfit_name": recommendation.outfit_name,
                "items": [
                    {
                        "product_id": item.product_id,
                        "name": products_by_id[item.product_id]["name"],
                        "brand": products_by_id[item.product_id]["brand"],
                        "price": products_by_id[item.product_id]["price"],
                        "image_url": products_by_id[item.product_id]["image_url"],
                        "image_path": products_by_id[item.product_id]["image_path"],
                        "product_url": products_by_id[item.product_id]["product_url"],
                        "reason": item.reason,
                    }
                    for item in recommendation.items
                ],
                "reason": recommendation.reason,
                "total_price": total_price,
                "remaining_budget": budget - total_price,
                "warnings": warnings,
            }

        # 予算オーバーの場合は再提案
        if attempt < max_retries:

            input_text += f"""

【再提案の依頼】
前回の合計金額は {total_price:,}円でした。
予算は {budget:,}円です。

より価格の安い商品を選び直してください。
必ず予算以内に収めてください。
存在する商品IDだけを使用してください。
"""

    raise ValueError(
        f"{max_retries + 1}回提案しましたが、予算以内に収まりませんでした。"
    )
