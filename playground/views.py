from django.shortcuts import render
from django.http import HttpResponse
from store.models import Product, OrderItem, Customer, Order

from django.db.models import Q

# Create your views here.


def say_hello(request):
    # And operation
    # query_set = Product.objects.filter(unit_price__gt=10).filter(inventory__lt=200)
    # OR operation
    # query_set = Product.objects.filter(Q(inventory__gt=130) | Q(unit_price__gt=130))
    # products = Product.objects.filter(unit_price__gt=50)
    # collection =
    
    # Sorting data,
    # query_set = Product.objects.order_by("unit_price", "-title")
    # earliest 
    # query_set = Product.objects.earliest("unit_price")
    # latest 
    # query_set = Product.objects.latest("unit_price")
    # Limit 
    # query_set = Product.objects.all()[5:10]
    # specific field returns
    # query_set = Product.objects.values('id', 'title')
    # specific field with relative relation : means two table relation
    
    # query_set = Product.objects.filter(id__in = OrderItem.objects.values_list('product_id').distinct()).order_by("title")
    
    # related tables
    # use select_related -> relation (1)
    # use prefetch_related -> relation (n) -> promotion on product table
    # query_set = Product.objects.select_related("collection").all()
    # query_set = Product.objects.prefetch_related("promotions").all()
    
    # merge both queries
    # query_set = Product.objects.prefetch_related("promotions").select_related('collection').all()
    # Get the last 5 orders with their customer , and item, (include product)
    # query_set = OrderItem.objects.select_related("order__customer").reverse()[:5].select_related("product")
    
    query_set = Order.objects.select_related("customer").order_by("-placed_at")[:5]
    
    # print(f"Products ", query_set)
    return render(request, "store/template.html", {"products": list(query_set)})
