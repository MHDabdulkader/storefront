# from django.shortcuts import render
# from django.http import HttpResponse
# from store.models import Product, OrderItem, Customer, Order
# from django.db.models import Value, F, Count
# from django.db.models import Q

# # Create your views here.


# def say_hello(request):
#     # And operation
#     # query_set = Product.objects.filter(unit_price__gt=10).filter(inventory__lt=200)
#     # OR operation
#     # query_set = Product.objects.filter(Q(inventory__gt=130) | Q(unit_price__gt=130))
#     # products = Product.objects.filter(unit_price__gt=50)
#     # collection =
    
#     # Sorting data,
#     # query_set = Product.objects.order_by("unit_price", "-title")
#     # earliest 
#     # query_set = Product.objects.earliest("unit_price")
#     # latest 
#     # query_set = Product.objects.latest("unit_price")
#     # Limit 
#     # query_set = Product.objects.all()[5:10]
#     # specific field returns
#     # query_set = Product.objects.values('id', 'title')
#     # specific field with relative relation : means two table relation
    
#     # query_set = Product.objects.filter(id__in = OrderItem.objects.values_list('product_id').distinct()).order_by("title")
    
#     # related tables
#     # use select_related -> relation (1)
#     # use prefetch_related -> relation (n) -> promotion on product table
#     # query_set = Product.objects.select_related("collection").all()
#     # query_set = Product.objects.prefetch_related("promotions").all()
    
#     # merge both queries
#     # query_set = Product.objects.prefetch_related("promotions").select_related('collection').all()
#     # Get the last 5 orders with their customer , and item, (include product)
#     # query_set = OrderItem.objects.select_related("order__customer").reverse()[:5].select_related("product")
    
#     # query_set = Order.objects.select_related("customer").order_by("-placed_at")[:5]
    
#     # print(f"Products ", query_set)
    
#     # add new column on object. not no db
#     # query_set = Customer.objects.annotate(is_new = Value(True))
#     # query_set = Customer.objects.annotate(new_id=F("id"))
    
#     # grouping : count all customer order
#     # query_set = Customer.objects.annotate(
#     #     order_count=Count('order')
#     # )
    
#     # Expression wrapper
    
    
#     return render(request, "store/template.html", {"users": list(query_set)})



# connect two or more app

# from django.shortcuts import render
# from django.contrib.contenttypes.models import ContentType

# from store.models import Product
# from tags.models import tagItem

# def say_hello(request):
#     query_set = tagItem.objects.get_tags_for(Product, 1)
    
#     return render(request, "store/template.html", {"users": list(query_set)})


# Query_set cache
# from django.shortcuts import render
# from store.models import Product
# from tags.models import tagItem

# def say_hello(request):
#     query_set = Product.objects.all()
#     query_set[0]
#     list(query_set)
#     return render(request, "store/template.html", {"users": list(query_set)})





# create objects:
# from django.shortcuts import render
# from store.models import Product, Collection
# from tags.models import tagItem

# def say_hello(request):
#     collection = Collection()
#     collection.title = "Video games"
#     collection.feature_product = Product(pk=2)
#     collection.save()
#     return render(request, "store/template.html", )


# update objects:
# from django.shortcuts import render
# from store.models import Product, Collection
# from tags.models import tagItem

# def say_hello(request):
#     collection = Collection.objects.get(pk=35)
#     collection.title = "Games"
#     collection.feature_product = None
#     collection.save()
#     return render(request, "store/template.html", )


# transaction

from django.shortcuts import render
from django.db import transaction
from store.models import Product, Collection, Order, OrderItem
from tags.models import tagItem


def say_hello(request):
    
    with transaction.atomic(): 
        order = Order()
        order.customer_id = 1
        order.save()
        
        
        item = OrderItem()
        item.order = order
        item.product_id = 2
        item.quantity = 10
        item.unit_price = 100
        item.save()
     
    
    return render(request, "store/template.html", )   