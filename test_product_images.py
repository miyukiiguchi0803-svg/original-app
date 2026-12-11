
import json
from pathlib import Path

# 商品データを読み込む
with open("data/products.json", "r", encoding="utf-8") as file:
    products = json.load(file)

# 画像を確認
for product in products:
    image_path = Path(product["image_path"])

    if image_path.exists() and image_path.stat().st_size > 0:
        print(f"OK: {product['id']} - {product['name']}")
    else:
        print(f"NG: {product['id']} - 画像を読み込めません")

print("\n画像チェック完了！")
