import os
from dotenv import load_dotenv
from openai import OpenAI

# .envからAPIキーを読み込む
load_dotenv(override=True)

# OpenAI APIクライアントを作成
client = OpenAI()

# AIにリクエストを送信
product_list_text = open('data/products.json', 'r', encoding='utf-8').read()
input_text = f"""
{product_list_text}

↑商品データです。
春っぽいコーデを考えて
"""
response = client.responses.create(
    model="gpt-6-luna",
    input=input_text,
)

# AIの回答を表示
print(response.output_text)
