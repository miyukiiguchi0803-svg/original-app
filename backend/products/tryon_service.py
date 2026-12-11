
import base64
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from .models import Product


# ==========================================
# 1. OpenAI APIの準備
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")


# ==========================================
# 2. バーチャル試着処理
# ==========================================

def get_product_image(product_id: str):
    """
    商品IDから商品情報と画像パスを取得する
    """

    product = Product.objects.get(product_id=product_id)

    project_root = Path(__file__).resolve().parents[2]

    product_path = Path(product.image_path)

    if not product_path.is_absolute():
        product_path = project_root / product_path

    if not product_path.exists():
        raise FileNotFoundError(
            f"商品画像がありません: {product_path}"
        )

    return product, product_path


def generate_virtual_tryon(
    person_path: Path,
    product_items: list[dict],
) -> bytes:

    if not person_path.exists():
        raise FileNotFoundError("人物画像がありません")

    if not product_items:
        raise ValueError("試着する商品がありません")

    for item in product_items:
        if not item["path"].exists():
            raise FileNotFoundError(
                f"商品画像がありません: {item['path']}"
            )

    client = OpenAI()

    product_descriptions = "\n".join(
        [
            f"Image {i + 2}: {item['name']} "
            f"(Category: {item['category']})"
            for i, item in enumerate(product_items)
        ]
    )

    prompt = f"""
Create a photorealistic full-outfit virtual try-on image.

Image 1 is the person reference.

The following images are actual clothing product references:
{product_descriptions}

Dress the person in ALL the products shown in the reference images.

Important requirements:
- Apply each product to the correct body area according to its category.
- Reproduce each product's color, shape, details and fabric faithfully.
- Do not omit any of the provided products.
- Do not invent additional clothing items.
- Preserve the person's face, hairstyle and body proportions.
- Preserve the original pose and background.
- Make all clothing items look naturally coordinated together.
- Make the result look like a realistic fashion photograph.
"""

    from contextlib import ExitStack

    with ExitStack() as stack:
        person_image = stack.enter_context(
            open(person_path, "rb")
        )

        product_images = [
            stack.enter_context(open(item["path"], "rb"))
            for item in product_items
        ]

        result = client.images.edit(
            model="gpt-image-2.5-sunburst",
            image=[person_image] + product_images,
            prompt=prompt
        )

    image_data = result.data[0].b64_json

    if not image_data:
        raise RuntimeError("画像が生成されませんでした")

    return base64.b64decode(image_data)
