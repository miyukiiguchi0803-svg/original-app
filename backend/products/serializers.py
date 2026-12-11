
from rest_framework import serializers
from .models import Product


class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product

        fields = [
            "product_id",
            "name",
            "brand",
            "category",
            "price",
            "colors",
            "seasons",
            "occasions",
            "style_tags",
            "product_url",
            "image_url",
            "image_path",
        ]

