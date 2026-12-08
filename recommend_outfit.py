
from dotenv import load_dotenv
from openai import OpenAI

from pydantic import BaseModel
from typing import List

import json
from pathlib import Path


# ==========================================
# 1. AIの回答形式を定義
# ==========================================

class OutfitItem(BaseModel):
    product_id: str
    reason: str


class OutfitRecommendation(BaseModel):
    outfit_name: str
    items: List[OutfitItem]
    reason: str


# ==========================================
# 2. OpenAI APIの準備
# ==========================================

load_dotenv(override=True)
client = OpenAI()


# ==========================================
# 3. 商品データの読み込み
# ==========================================

data_path = Path("data/products.json")

with data_path.open("r", encoding="utf-8") as file:
    products = json.load(file)

print(f"商品データを読み込みました：{len(products)}件")


# ==========================================
# 4. ユーザーの希望条件
# ==========================================

budget = 20000

user_conditions = f"""
春らしい、きれいめなコーディネートを提案してください。
普段のお出かけに使える、自然でおしゃれな組み合わせが希望です。

予算は {budget:,} 円以内です。
予算を超えないように商品を選んでください。
"""


# ==========================================
# 5. AIに渡す商品データと指示を作成
# ==========================================

product_list_text = json.dumps(products, ensure_ascii=False)

input_text = f"""
以下は、実際に販売されている商品データです。

{product_list_text}

【ユーザーの希望】
{user_conditions}

【指示】
- 商品データに存在する商品IDだけを選んでください。
- 商品名や商品IDを新しく作らないでください。
- 商品同士の色や雰囲気の相性を考えてください。
- 選んだ商品ごとに理由を説明してください。
- コーディネート全体の名前と説明を付けてください。
"""


# ==========================================
# 6. 商品IDと商品データを紐付ける
# ==========================================

products_by_id = {
    product["id"]: product
    for product in products
}


# ==========================================
# 7. コーディネート内容の検証
# ==========================================

def validate_outfit(items, products_by_id):

    errors = []
    warnings = []

    # 商品IDの重複チェック
    product_ids = [item.product_id for item in items]

    if len(product_ids) != len(set(product_ids)):
        errors.append("同じ商品が重複して選ばれています。")

    # 商品カテゴリーの確認
    categories = [
        products_by_id[item.product_id]["category"]
        for item in items
    ]

    # 同じカテゴリーの商品が複数ないか確認
    for category in set(categories):
        if categories.count(category) > 1:
            warnings.append(
                f"{category}の商品が複数選ばれています。"
            )

    # 必要なカテゴリーが揃っているか確認
    required_categories = {"tops", "bottoms", "shoes"}

    missing_categories = required_categories - set(categories)

    if missing_categories:
        warnings.append(
            f"不足しているカテゴリー：{', '.join(sorted(missing_categories))}"
        )

    return errors, warnings


# ==========================================
# 8. AIの提案・予算チェック・再提案
# ==========================================

max_retries = 2

current_input_text = input_text

recommendation = None
total_price = None
is_within_budget = False

for attempt in range(max_retries + 1):

    print(f"\n===== AI提案 {attempt + 1}回目 =====")

    # AIにコーディネートを依頼
    response = client.responses.parse(
        model="gpt-6-luna",
        input=[
            {
                "role": "system",
                "content": "あなたは日本のファッションに詳しいスタイリストです。"
            },
            {
                "role": "user",
                "content": current_input_text
            }
        ],
        text_format=OutfitRecommendation,
        max_output_tokens=1500
    )

    recommendation = response.output_parsed

    # AIから回答を取得できなかった場合
    if recommendation is None:
        print("AIから回答を取得できませんでした。")
        break

    # 商品IDの検証
    invalid_ids = [
        item.product_id
        for item in recommendation.items
        if item.product_id not in products_by_id
    ]

    if invalid_ids:
        print(f"存在しない商品IDがあります：{invalid_ids}")
        recommendation = None
        break

    # コーディネート内容の検証
    errors, warnings = validate_outfit(
        recommendation.items,
        products_by_id
    )

    # エラーがある場合
    if errors:
        print("\n===== 検証エラー =====")

        for error in errors:
            print(f"ERROR：{error}")

        recommendation = None
        break

    # 警告がある場合
    if warnings:
        print("\n===== 検証警告 =====")

        for warning in warnings:
            print(f"WARNING：{warning}")

    else:
        print("コーディネート内容の検証に成功しました！")

    # 合計金額を計算
    total_price = sum(
        products_by_id[item.product_id]["price"]
        for item in recommendation.items
    )

    print(f"コーディネート名：{recommendation.outfit_name}")
    print(f"合計金額：{total_price:,}円")

    # 予算チェック
    if total_price <= budget:

        print(f"予算内です！（残り {budget - total_price:,}円）")
        is_within_budget = True
        break

    else:

        over_budget = total_price - budget

        print(f"予算オーバーです！（超過 {over_budget:,}円）")

        # 再提案の回数が残っている場合
        if attempt < max_retries:

            current_input_text = f"""
{input_text}

【再提案の依頼】
前回のコーディネートは予算を超えていました。

前回の合計金額：{total_price:,}円
予算：{budget:,}円
超過金額：{over_budget:,}円

商品データの中から、より価格の安い商品を選び直してください。
必ず予算 {budget:,} 円以内に収めてください。
商品の品質やコーディネート全体のバランスも考慮してください。
存在する商品IDだけを使用してください。
"""

            print("AIに再提案を依頼します。")


# ==========================================
# 9. 最終結果を表示
# ==========================================

if recommendation is not None:

    print("\n===== 最終コーディネート提案 =====")
    print(recommendation.model_dump_json(indent=2))

    if is_within_budget:

        print(f"\n最終合計金額：{total_price:,}円")
        print(f"予算残額：{budget - total_price:,}円")

    else:

        print("\n最大回数まで再提案しましたが、予算内に収まりませんでした。")
        print(f"最終合計金額：{total_price:,}円")
        print(f"予算：{budget:,}円")

else:
    print("\n有効なコーディネートを取得できませんでした。")
