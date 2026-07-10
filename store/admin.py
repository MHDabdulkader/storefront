from typing import Any

from django.contrib import admin
from django.db.models import Count
from django.db.models.query import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html
from django.urls import reverse
from django.utils.http import urlencode



from . import models

# Register your models here.


class InvertoryFilter(admin.SimpleListFilter):
    title = "inventory"
    parameter_name = "inventory"

    def lookups(self, request, model_admin):
        return [("<150", "Low"), (">150", "High")]

    def queryset(self, request, queryset: QuerySet):
        if self.value() == "<150":
            return queryset.filter(inventory__lt=150)
        elif self.value() == ">150":
            return queryset.filter(inventory__gt=150)

  

@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    autocomplete_fields = ["collection"]
    prepopulated_fields = {"slug": ["title"]}
    
    
    list_display = ["title", "unit_price", "inventory_status", "collection_title"]
    list_editable = ["unit_price"]
    list_filter = ["collection", "updated_at", InvertoryFilter]
    list_per_page = 5
    list_select_related = ["collection"]
    search_fields=["title"]

    def collection_title(self, product):
        return product.collection.title

    @admin.display(ordering="inventory")
    def inventory_status(self, product):
        return "Low" if product.inventory < 150 else "Ok"


@admin.register(models.Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ["first_name", "last_name", "membership", "order_count"]
    list_editable = ["membership"]
    list_per_page = 5

    search_fields = ["first_name__istartswith", "last_name__istartswith"]

    ordering = ["first_name", "last_name"]

    def order_count(self, customer):
        url = (
            reverse("admin:store_order_changelist")
            + "?"
            + urlencode({"customer__id": str(customer.id)})
        )

        return format_html("<a href={}>{}</a>", url, customer.order_count)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(order_count=Count("order"))


@admin.register(models.OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = [
        "product_title",
        "customer_name",
        "quantity",
        "order_status",
        "unit_price",
        "product_inventory",
    ]
    list_select_related = ["product", "order"]

    list_editable = ["quantity"]

    list_per_page = 10

    def product_title(self, order):
        return order.product.title

    def customer_name(self, order):
        return order.order.customer.first_name

    def order_status(self, order):
        return order.order.payment_status

    def product_inventory(self, order):
        return order.product.inventory

    def unit_price(self, order):
        return order.product.unit_price


@admin.register(models.Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ["title", "product_count"]
    search_fields = ["title"]

    def product_count(self, collection):
        url = (
            reverse("admin:store_product_changelist")
            + "?"
            + urlencode({"collection__id": str(collection.id)})
        )
        return format_html("<a href={}>{}</a>", url, collection.product_count)

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(product_count=Count("product"))


class OrderItemInline(admin.StackedInline):
    autocomplete_fields=['product']
    model = models.OrderItem
    
    extra = 0


@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):
    autocomplete_fields = ["customer"]
    inlines = [OrderItemInline]
    list_display = ["id", "placed_at", "customer"]
    search_fields=['title']


# admin.site.register(models.Collection)
