import os
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()

# APIキーを取得する
api_key = os.getenv("OPENAI_API_KEY")

# APIキーが読み込めたか確認する
if api_key:
    print("APIキーの読み込みに成功しました！")
else:
    print("APIキーが見つかりません。")