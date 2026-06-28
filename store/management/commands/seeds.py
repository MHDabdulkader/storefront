# store/management/commands/seed.py

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.utils.text import slugify
from django.utils import timezone

from store.models import (
    Collection, Product, Promotion, Customer,
    Order, OrderItem, Cart, CartItem  # ← Added missing imports
)
from likes.models import LikedItem
from tags.models import tag, tagItem

class Command(BaseCommand):
    def handle(self, *args, **options):
        self.seed_store()
        self.seed_orders()      # ← New method
        self.seed_cart()        # ← New method
        self.seed_tags()
        self.seed_likes()
        
        self.stdout.write(self.style.SUCCESS("✅ All 3 apps seeded!"))

    def seed_store(self):
        """Seed collections, products, promotions, customers"""
        self.stdout.write("🏪 Seeding STORE...")
        
        # Collections
        collections = []
        for i in range(5):
            col, _ = Collection.objects.get_or_create(
                title=f"Collection {i+1}",
                defaults={'created_at': timezone.now()}
            )
            collections.append(col)
        
        # Promotions
        promotions = []
        for i in range(5):
            promo, _ = Promotion.objects.get_or_create(
                description=f"Promo {i+1}",
                defaults={'discount': 10.0 + i*5}
            )
            promotions.append(promo)
        
        # Products
        products_to_create = []
        for i in range(15):
            products_to_create.append(
                Product(
                    title=f"Product {i+1}",
                    slug=slugify(f"product-{i+1}"),
                    description=f"Description for product {i+1}",
                    unit_price=19.99 + i,
                    inventory=100 + i*10,
                    collection=collections[i % len(collections)]
                )
            )
        
        Product.objects.bulk_create(products_to_create, ignore_conflicts=True)
        
        # Add promotions to products
        for product in Product.objects.all():
            product.promotions.set(promotions[:2])
        
        # Customers
        customers_to_create = []
        for i in range(10):
            customers_to_create.append(
                Customer(
                    first_name=f"Customer{i+1}",
                    last_name="Test",
                    email=f"customer{i+1}@test.com",
                    phone="1234567890"
                )
            )
        Customer.objects.bulk_create(customers_to_create, ignore_conflicts=True)
        
        self.stdout.write(f"✓ Collections: {Collection.objects.count()}")
        self.stdout.write(f"✓ Products: {Product.objects.count()}")
        self.stdout.write(f"✓ Promotions: {Promotion.objects.count()}")
        self.stdout.write(f"✓ Customers: {Customer.objects.count()}")

    def seed_orders(self):
        """Seed orders and order items"""
        self.stdout.write("📦 Seeding ORDERS...")
        
        customers = list(Customer.objects.all())
        products = list(Product.objects.all())
        
        if not customers or not products:
            self.stdout.write("⚠️  No customers or products found!")
            return
        
        # Create orders
        orders_to_create = []
        for i in range(10):
            orders_to_create.append(
                Order(
                    placed_at=timezone.now(),
                    payment_status=Order.PAYMENT_STATUS_PENDING if i % 2 == 0 else Order.PAYMENT_STATUS_COMPLETE,
                    customer=customers[i % len(customers)]
                )
            )
        
        Order.objects.bulk_create(orders_to_create, ignore_conflicts=True)
        
        # Create order items
        orders = list(Order.objects.all())
        order_items_to_create = []
        
        for order in orders:
            # Each order has 2-3 items
            for j in range(2):
                product = products[j % len(products)]
                order_items_to_create.append(
                    OrderItem(
                        quantity=1 + j,
                        order=order,
                        product=product,
                        unit_price=product.unit_price
                    )
                )
        
        OrderItem.objects.bulk_create(order_items_to_create, ignore_conflicts=True)
        
        self.stdout.write(f"✓ Orders: {Order.objects.count()}")
        self.stdout.write(f"✓ Order Items: {OrderItem.objects.count()}")

    def seed_cart(self):
        """Seed shopping carts and cart items"""
        self.stdout.write("🛒 Seeding CARTS...")
        
        products = list(Product.objects.all())
        
        if not products:
            self.stdout.write("⚠️  No products found!")
            return
        
        # Create carts
        carts_to_create = []
        for i in range(8):
            carts_to_create.append(
                Cart(created_at=timezone.now())
            )
        
        Cart.objects.bulk_create(carts_to_create, ignore_conflicts=True)
        
        # Create cart items
        carts = list(Cart.objects.all())
        cart_items_to_create = []
        
        for cart in carts:
            # Each cart has 2-3 items
            for j in range(2):
                product = products[j % len(products)]
                cart_items_to_create.append(
                    CartItem(
                        cart=cart,
                        product=product,
                        quantity=1 + j,
                        unit_price=product.unit_price
                    )
                )
        
        CartItem.objects.bulk_create(cart_items_to_create, ignore_conflicts=True)
        
        self.stdout.write(f"✓ Carts: {Cart.objects.count()}")
        self.stdout.write(f"✓ Cart Items: {CartItem.objects.count()}")

    def seed_tags(self):
        """Seed tags and tag items"""
        self.stdout.write("🏷️  Seeding TAGS...")
        
        tag_names = ['Electronics', 'Fashion', 'Home', 'Books', 'Sports']
        tags_list = []
        for tag_name in tag_names:
            tag_obj, _ = tag.objects.get_or_create(title=tag_name)
            tags_list.append(tag_obj)
        
        product_ct = ContentType.objects.get_for_model(Product)
        products = list(Product.objects.all())
        
        tag_items_to_create = []
        for idx, product in enumerate(products):
            for tag_obj in tags_list[idx % len(tags_list): (idx % len(tags_list)) + 2]:
                tag_items_to_create.append(
                    tagItem(
                        tag=tag_obj,
                        content_type=product_ct,
                        object_id=product.id
                    )
                )
        
        tagItem.objects.bulk_create(tag_items_to_create, ignore_conflicts=True)
        
        self.stdout.write(f"✓ Tags: {tag.objects.count()}")
        self.stdout.write(f"✓ Tag Items: {tagItem.objects.count()}")

    def seed_likes(self):
        """Seed likes"""
        self.stdout.write("❤️  Seeding LIKES...")
        
        users = []
        for i in range(8):
            user, _ = User.objects.get_or_create(
                username=f"user{i+1}",
                defaults={
                    'email': f"user{i+1}@test.com",
                    'first_name': f"User{i+1}"
                }
            )
            users.append(user)
        
        product_ct = ContentType.objects.get_for_model(Product)
        products = list(Product.objects.all())
        
        liked_items_to_create = []
        for user in users:
            for product in products[:8]:
                liked_items_to_create.append(
                    LikedItem(
                        counts=1,
                        users=user,
                        content_type=product_ct,
                        object_id=product.id
                    )
                )
        
        LikedItem.objects.bulk_create(liked_items_to_create, ignore_conflicts=True)
        
        self.stdout.write(f"✓ Users: {User.objects.filter(username__startswith='user').count()}")
        self.stdout.write(f"✓ Liked Items: {LikedItem.objects.count()}")