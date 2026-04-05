"""
Management command to seed the perf_demo app with realistic data.

Creates 50 customers, 30 products, 200 orders (each with 2-5 items).
All orders are assigned to a "demo" user (created if it doesn't exist).
"""

import random
import textwrap

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from perf_demo.models import Customer, Order, OrderItem, Product


# Realistic-ish names
FIRST_NAMES = [
    "Aarav",
    "Priya",
    "Rohan",
    "Ananya",
    "Vikram",
    "Meera",
    "Arjun",
    "Diya",
    "Karan",
    "Neha",
    "Siddharth",
    "Ishaan",
    "Kavya",
    "Rahul",
    "Pooja",
    "Aditya",
    "Sneha",
    "Amit",
    "Riya",
    "Varun",
    "Simran",
    "Nikhil",
    "Tanvi",
    "Manish",
    "Sakshi",
    "Rajesh",
    "Swati",
    "Gaurav",
    "Deepika",
    "Harsh",
    "Nisha",
    "Kunal",
    "Shruti",
    "Mohit",
    "Divya",
    "Akash",
    "Pallavi",
    "Suresh",
    "Ritika",
    "Vivek",
    "Megha",
    "Pankaj",
    "Komal",
    "Ashish",
    "Bhavna",
    "Tushar",
    "Anjali",
    "Yash",
    "Preeti",
    "Dhruv",
]

LAST_NAMES = [
    "Sharma",
    "Verma",
    "Patel",
    "Singh",
    "Kumar",
    "Gupta",
    "Joshi",
    "Reddy",
    "Nair",
    "Shah",
    "Mehta",
    "Das",
    "Rao",
    "Iyer",
    "Chopra",
    "Kapoor",
    "Banerjee",
    "Mishra",
    "Desai",
    "Malhotra",
]

PRODUCT_NAMES = [
    "Wireless Earbuds Pro",
    "USB-C Hub 7-in-1",
    "Mechanical Keyboard TKL",
    "Laptop Stand Adjustable",
    "4K Webcam",
    "Noise-Cancelling Headphones",
    "Smart LED Desk Lamp",
    "Portable SSD 1TB",
    "Ergonomic Mouse",
    "Monitor Arm",
    "Thunderbolt Dock",
    "Mesh Wi-Fi Router",
    "Bluetooth Speaker",
    "Cable Organiser",
    "Screen Protector Pack",
    "Phone Stand MagSafe",
    "Charging Pad Wireless",
    "HDMI Cable 2.1",
    "Power Bank 20000mAh",
    "Webcam Cover Slide",
    "Microphone USB",
    'Ring Light 12"',
    "Wrist Rest Gel",
    "Docking Station",
    "Smart Plug 4-Pack",
    'External Monitor 27"',
    "Keyboard Wrist Pad",
    "Mouse Pad XL",
    "Cable Clips 20-Pack",
    "Screen Cleaning Kit",
]

STATUSES = ["pending", "processing", "shipped", "delivered", "cancelled"]


def _big_description():
    """Generate a ~2 KB product description to make over-fetching visible."""
    return (
        textwrap.dedent("""\
        This premium product features cutting-edge technology and exceptional
        build quality. Designed for professionals who demand reliability and
        performance, it comes with a comprehensive warranty and dedicated
        customer support. The ergonomic design ensures comfortable extended use,
        while the robust construction withstands daily wear and tear. Compatible
        with all major platforms and operating systems. Includes quick-start
        guide, USB cable, carrying case, and additional accessories.

        Technical specifications: dimensions 15 × 8 × 3 cm, weight 280 g,
        operating temperature 0–40 °C, input voltage 5 V / 2 A, Bluetooth 5.3,
        Wi-Fi 6E, USB-C 3.2 Gen 2. Certification: CE, FCC, RoHS.

        Package contents: 1 × main unit, 1 × USB-C to USB-C cable (1 m),
        1 × USB-C to USB-A adapter, 1 × carrying pouch, 1 × quick-start guide,
        1 × warranty card. Available in Midnight Black, Arctic White, and
        Space Grey finishes.
    """)
        * 2
    )  # ~2 KB


class Command(BaseCommand):
    help = "Seed the perf_demo app with sample data (50 customers, 30 products, 200 orders)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Delete existing perf_demo data before seeding.",
        )

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing perf_demo data...")
            OrderItem.objects.all().delete()
            Order.objects.all().delete()
            Product.objects.all().delete()
            Customer.objects.all().delete()
            self.stdout.write(self.style.SUCCESS("  Cleared."))

        # Create or get demo user
        demo_user, created = User.objects.get_or_create(
            username="demo",
            defaults={"email": "demo@example.com", "is_staff": True},
        )
        if created:
            demo_user.set_password("demo1234")
            demo_user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    "Created demo user (username: demo, password: demo1234)"
                )
            )
        else:
            self.stdout.write(f"Using existing user: {demo_user.username}")

        # Customers
        self.stdout.write("Creating 50 customers...")
        customers = []
        for i, first in enumerate(FIRST_NAMES[:50]):
            last = LAST_NAMES[i % len(LAST_NAMES)]
            c = Customer.objects.create(
                name=f"{first} {last}",
                email=f"{first.lower()}.{last.lower()}@example.com",
            )
            customers.append(c)

        # Products
        self.stdout.write("Creating 30 products...")
        products = []
        for name in PRODUCT_NAMES[:30]:
            p = Product.objects.create(
                name=name,
                price=round(random.uniform(9.99, 499.99), 2),
                description=_big_description(),
                metadata_json={
                    "sku": f"SKU-{random.randint(10000, 99999)}",
                    "weight_g": random.randint(50, 2000),
                    "dimensions_cm": [
                        random.randint(5, 30),
                        random.randint(5, 20),
                        random.randint(1, 10),
                    ],
                },
            )
            products.append(p)

        # Orders + Items
        self.stdout.write("Creating 200 orders with 2-5 items each...")
        now = timezone.now()
        for i in range(200):
            customer = random.choice(customers)
            order = Order.objects.create(
                user=demo_user,
                customer=customer,
                status=random.choice(STATUSES),
                total_amount=0,
                created_at=now - timezone.timedelta(days=random.randint(0, 90)),
            )
            # 2-5 items per order
            num_items = random.randint(2, 5)
            total = 0
            chosen_products = random.sample(products, min(num_items, len(products)))
            for product in chosen_products:
                qty = random.randint(1, 4)
                item_price = product.price * qty
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=qty,
                    price=item_price,
                )
                total += item_price
            order.total_amount = round(total, 2)
            order.save(update_fields=["total_amount"])

        total_items = OrderItem.objects.count()
        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone! Seeded: 50 customers, 30 products, 200 orders, {total_items} order items."
            )
        )
        self.stdout.write(
            self.style.SUCCESS("Login with username: demo, password: demo1234")
        )
