
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from products.models import Product


class Command(BaseCommand):
    help = "JSONファイルから商品データを取り込む"

    def handle(self, *args, **options):

        # JSONファイルの場所
        json_path = Path(__file__).resolve().parents[4] / "data" / "products.json"

        # JSONデータを読み込む
        with open(json_path, "r", encoding="utf-8") as file:
            products = json.load(file)

        # 商品データを1件ずつ登録・更新
        for item in products:

            Product.objects.update_or_create(
                product_id=item["id"],
                defaults={
                    "name": item["name"],
                    "brand": item["brand"],
                    "category": item["category"],
                    "price": item["price"],
                    "colors": item["colors"],
                    "seasons": item["seasons"],
                    "occasions": item["occasions"],
                    "style_tags": item["style_tags"],
                    "product_url": item.get("product_url", ""),
                    "image_url": item.get("image_url", ""),
                    "image_path": item.get("image_path", ""),
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"{len(products)}件の商品データを取り込みました！"
            )
        )
