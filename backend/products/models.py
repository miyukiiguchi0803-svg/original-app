
from django.db import models


class Product(models.Model):
    # 商品ID
    product_id = models.CharField(max_length=20, unique=True)

    # 商品名・ブランド
    name = models.CharField(max_length=200)
    brand = models.CharField(max_length=100)

    # 商品カテゴリー
    category = models.CharField(max_length=50)

    # 価格
    price = models.PositiveIntegerField()

    # 色・季節・用途・スタイルタグ
    colors = models.JSONField(default=list)
    seasons = models.JSONField(default=list)
    occasions = models.JSONField(default=list)
    style_tags = models.JSONField(default=list)

    # 商品ページ・画像
    product_url = models.URLField(blank=True)
    image_url = models.URLField(blank=True)
    image_path = models.CharField(max_length=500, blank=True)

    # 登録・更新日時
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.brand} - {self.name}"
