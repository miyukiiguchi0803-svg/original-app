
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# ==========================================
# 1. OpenAI APIの準備
# ==========================================

load_dotenv()
client = OpenAI()


# ==========================================
# 2. 入力画像の指定
# ==========================================

person_path = Path("images/person.png")
product_path = Path("images/products/D001.png")

# 画像ファイルの存在確認
if not person_path.exists():
    raise FileNotFoundError(f"人物画像がありません: {person_path}")

if not product_path.exists():
    raise FileNotFoundError(f"商品画像がありません: {product_path}")


# ==========================================
# 3. 画像編集APIの実行
# ==========================================

prompt = """
Create a photorealistic virtual try-on image.

Image 1 is the person reference.
Image 2 is the clothing product reference.

Replace the person's current top with the exact blouse
shown in Image 2.

Important requirements:
- Preserve the person's face, hairstyle and body proportions.
- Preserve the original pose and full-body composition.
- Reproduce the blouse's color, shape, neckline,
  bow details, sleeves and fabric as faithfully as possible.
- Do not invent additional clothing details.
- Keep the background unchanged.
- Make the result look like a realistic fashion photograph.
"""

with open(person_path, "rb") as person_image, \
     open(product_path, "rb") as product_image:

    result = client.images.edit(
        model="gpt-image-2.5-sunburst",
        image=[person_image, product_image],
        prompt=prompt
    )


# ==========================================
# 4. 生成画像を保存
# ==========================================

image_data = result.data[0].b64_json

if not image_data:
    raise RuntimeError("画像が生成されませんでした")

output_path = Path("images/tryon_D001.png")

output_path.write_bytes(
    base64.b64decode(image_data)
)

print("バーチャル試着画像を生成しました！")
print(f"保存先：{output_path}")

