
from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "product_id",
        "name",
        "brand",
        "category",
        "price",
    )

    search_fields = (
        "product_id",
        "name",
        "brand",
    )

    list_filter = (
        "brand",
        "category",
    )
