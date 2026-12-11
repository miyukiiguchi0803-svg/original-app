
import json
from pathlib import Path

# ==========================================
# 1. 商品データの読み込み
# ==========================================

data_path = Path("data/products.json")

with data_path.open("r", encoding="utf-8") as file:
    products = json.load(file)


# ==========================================
# 2. 商品画像のパスを設定
# ==========================================

image_dir = Path("images/products")

for product in products:

    product_id = product["id"]
    image_path = image_dir / f"{product_id}.jpg"

    if image_path.exists():
        product["image_path"] = str(image_path)
    else:
        product["image_path"] = None
        print(f"画像が見つかりません：{product_id}.jpg")


# ==========================================
# 3. 商品データを保存
# ==========================================

with data_path.open("w", encoding="utf-8") as file:
    json.dump(products, file, ensure_ascii=False, indent=2)


# ==========================================
# 4. 結果を表示
# ==========================================

registered_images = sum(
    1 for product in products
    if product["image_path"] is not None
)

print(f"商品数：{len(products)}件")
print(f"画像登録数：{registered_images}件")
print("画像パスの設定が完了しました！")
