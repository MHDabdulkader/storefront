# store/management/commands/seed.py

import random
from faker import Faker

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.contenttypes.models import ContentType
from django.utils.text import slugify
from django.utils import timezone

from store.models import (
    Collection, Product, Promotion, Customer,
    Order, OrderItem, Cart, CartItem
)
from likes.models import LikedItem
from tags.models import tag, tagItem

fake = Faker()

# ---- Tune counts here ----
NUM_PRODUCTS = 150
NUM_CUSTOMERS = 50
NUM_ORDERS = 80
NUM_CARTS = 40
NUM_USERS = 30
NUM_PROMOTIONS = 10


class Command(BaseCommand):
    def handle(self, *args, **options):
        Faker.seed(42)  # remove for different data every run

        self.clear_data()
        self.seed_store()
        self.seed_orders()
        self.seed_cart()
        self.seed_tags()
        self.seed_likes()

        self.stdout.write(self.style.SUCCESS("✅ All apps seeded with Faker!"))

    # ---------------- CLEAR ----------------

    def clear_data(self):
        self.stdout.write("🧹 Clearing old data...")

        OrderItem.objects.all().delete()
        Order.objects.all().delete()
        CartItem.objects.all().delete()
        Cart.objects.all().delete()
        tagItem.objects.all().delete()
        tag.objects.all().delete()
        LikedItem.objects.all().delete()
        Product.objects.all().delete()
        Promotion.objects.all().delete()
        Customer.objects.all().delete()
        Collection.objects.all().delete()
        User.objects.exclude(is_superuser=True).exclude(is_staff=True).delete()

        self.stdout.write("✓ Old data cleared")

    # ---------------- STORE ----------------

    def seed_store(self):
        self.stdout.write("🏪 Seeding STORE...")

        collection_names = ["Electronics", "Fashion", "Home & Kitchen", "Books", "Sports"]
        collections = []
        for name in collection_names:
            col = Collection.objects.create(
                title=name,
                created_at=timezone.now()
            )
            collections.append(col)

        promotions = []
        for _ in range(NUM_PROMOTIONS):
            promo = Promotion.objects.create(
                description=fake.catch_phrase(),
                discount=fake.random_int(min=5, max=50)
            )
            promotions.append(promo)

        products_to_create = []
        used_slugs = set()
        for _ in range(NUM_PRODUCTS):
            title = fake.catch_phrase()
            slug = slugify(title)[:50]
            base_slug = slug
            i = 1
            while slug in used_slugs:
                slug = f"{base_slug}-{i}"[:50]
                i += 1
            used_slugs.add(slug)

            products_to_create.append(
                Product(
                    title=title,
                    slug=slug,
                    description=fake.paragraph(nb_sentences=3),
                    unit_price=fake.pyfloat(
                        left_digits=3, right_digits=2,
                        positive=True, min_value=9.99, max_value=299.99
                    ),
                    inventory=fake.random_int(min=0, max=500),
                    collection=random.choice(collections)
                )
            )
        Product.objects.bulk_create(products_to_create, batch_size=500)

        for product in Product.objects.all():
            product.promotions.set(random.sample(promotions, k=min(2, len(promotions))))

        customers_to_create = []
        for _ in range(NUM_CUSTOMERS):
            customers_to_create.append(
                Customer(
                    first_name=fake.first_name(),
                    last_name=fake.last_name(),
                    email=fake.unique.email(),
                    phone=fake.msisdn()[:15]
                )
            )
        Customer.objects.bulk_create(customers_to_create, batch_size=500)

        self.stdout.write(f"✓ Collections: {Collection.objects.count()}")
        self.stdout.write(f"✓ Products: {Product.objects.count()}")
        self.stdout.write(f"✓ Promotions: {Promotion.objects.count()}")
        self.stdout.write(f"✓ Customers: {Customer.objects.count()}")

    # ---------------- ORDERS ----------------

    def seed_orders(self):
        self.stdout.write("📦 Seeding ORDERS...")

        customers = list(Customer.objects.all())
        products = list(Product.objects.all())

        if not customers or not products:
            self.stdout.write("⚠️  No customers or products found!")
            return

        orders_to_create = []
        for _ in range(NUM_ORDERS):
            orders_to_create.append(
                Order(
                    placed_at=fake.date_time_between(
                        start_date='-90d', end_date='now',
                        tzinfo=timezone.get_current_timezone()
                    ),
                    payment_status=random.choice([
                        Order.PAYMENT_STATUS_PENDING,
                        Order.PAYMENT_STATUS_COMPLETE,
                        Order.PAYMENT_STATUS_FAILED,
                    ]),
                    customer=random.choice(customers)
                )
            )
        Order.objects.bulk_create(orders_to_create, batch_size=500)

        orders = list(Order.objects.all())
        order_items_to_create = []

        for order in orders:
            num_items = random.randint(1, 5)
            chosen_products = random.sample(products, k=min(num_items, len(products)))
            for product in chosen_products:
                order_items_to_create.append(
                    OrderItem(
                        quantity=random.randint(1, 5),
                        order=order,
                        product=product,
                        unit_price=product.unit_price
                    )
                )
        OrderItem.objects.bulk_create(order_items_to_create, batch_size=500)

        self.stdout.write(f"✓ Orders: {Order.objects.count()}")
        self.stdout.write(f"✓ Order Items: {OrderItem.objects.count()}")

    # ---------------- CART ----------------

    def seed_cart(self):
        self.stdout.write("🛒 Seeding CARTS...")

        products = list(Product.objects.all())
        if not products:
            self.stdout.write("⚠️  No products found!")
            return

        carts_to_create = [Cart(created_at=timezone.now()) for _ in range(NUM_CARTS)]
        Cart.objects.bulk_create(carts_to_create, batch_size=500)

        carts = list(Cart.objects.all())
        cart_items_to_create = []

        for cart in carts:
            num_items = random.randint(1, 4)
            chosen_products = random.sample(products, k=min(num_items, len(products)))
            for product in chosen_products:
                cart_items_to_create.append(
                    CartItem(
                        cart=cart,
                        product=product,
                        quantity=random.randint(1, 3),
                        unit_price=product.unit_price
                    )
                )
        CartItem.objects.bulk_create(cart_items_to_create, batch_size=500)

        self.stdout.write(f"✓ Carts: {Cart.objects.count()}")
        self.stdout.write(f"✓ Cart Items: {CartItem.objects.count()}")

    # ---------------- TAGS ----------------

    def seed_tags(self):
        self.stdout.write("🏷️  Seeding TAGS...")

        tag_names = ["Bestseller", "New Arrival", "On Sale", "Limited Stock", "Staff Pick"]
        tags_list = [tag.objects.create(title=name) for name in tag_names]

        product_ct = ContentType.objects.get_for_model(Product)
        products = list(Product.objects.all())

        tag_items_to_create = []
        for product in products:
            chosen_tags = random.sample(tags_list, k=random.randint(1, 3))
            for tag_obj in chosen_tags:
                tag_items_to_create.append(
                    tagItem(
                        tag=tag_obj,
                        content_type=product_ct,
                        object_id=product.id
                    )
                )
        tagItem.objects.bulk_create(tag_items_to_create, batch_size=500)

        self.stdout.write(f"✓ Tags: {tag.objects.count()}")
        self.stdout.write(f"✓ Tag Items: {tagItem.objects.count()}")

    # ---------------- LIKES ----------------

    def seed_likes(self):
        self.stdout.write("❤️  Seeding LIKES...")

        users = []
        for _ in range(NUM_USERS):
            username = fake.unique.user_name()
            user = User.objects.create(
                username=username,
                email=fake.unique.email(),
                first_name=fake.first_name(),
                last_name=fake.last_name(),
            )
            users.append(user)

        product_ct = ContentType.objects.get_for_model(Product)
        products = list(Product.objects.all())

        liked_items_to_create = []
        for user in users:
            liked_products = random.sample(products, k=min(random.randint(5, 20), len(products)))
            for product in liked_products:
                liked_items_to_create.append(
                    LikedItem(
                        counts=random.randint(1, 20),
                        users=user,
                        content_type=product_ct,
                        object_id=product.id
                    )
                )
        LikedItem.objects.bulk_create(liked_items_to_create, batch_size=500)

        self.stdout.write(f"✓ Users: {User.objects.count()}")
        self.stdout.write(f"✓ Liked Items: {LikedItem.objects.count()}")