from django.core.management.base import BaseCommand
from shipping.models import Product, Box, Order, OrderItem

class Command(BaseCommand):
    help = 'Seeds initial demonstration/sample data for products and shipping boxes.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("--- SEEDING DEMO DATA (NOT FOR PRODUCTION) ---"))

        # Seed Standard Boxes
        boxes_data = [
            {
                "code": "BOX-SMALL",
                "name": "Small Mailer Box",
                "internal_length": 20.0,
                "internal_width": 15.0,
                "internal_height": 10.0,
                "max_weight_capacity": 5.0,
                "cost": 1.50,
                "is_active": True,
            },
            {
                "code": "BOX-MEDIUM",
                "name": "Medium Standard Box",
                "internal_length": 35.0,
                "internal_width": 25.0,
                "internal_height": 20.0,
                "max_weight_capacity": 12.0,
                "cost": 3.00,
                "is_active": True,
            },
            {
                "code": "BOX-LARGE",
                "name": "Large Heavy-Duty Box",
                "internal_length": 50.0,
                "internal_width": 40.0,
                "internal_height": 30.0,
                "max_weight_capacity": 25.0,
                "cost": 5.50,
                "is_active": True,
            },
            {
                "code": "BOX-TALL",
                "name": "Tall Apparel Box",
                "internal_length": 25.0,
                "internal_width": 25.0,
                "internal_height": 45.0,
                "max_weight_capacity": 10.0,
                "cost": 3.25,
                "is_active": True,
            },
        ]

        created_boxes = 0
        for bdata in boxes_data:
            box, created = Box.objects.update_or_create(
                code=bdata["code"],
                defaults=bdata
            )
            if created:
                created_boxes += 1

        # Seed Demo Products
        products_data = [
            {
                "sku": "SKU-BOOK-01",
                "name": "Hardcover Novel",
                "length": 22.0,
                "width": 14.0,
                "height": 4.0,
                "weight": 0.8,
            },
            {
                "sku": "SKU-SHOES-01",
                "name": "Running Shoes",
                "length": 32.0,
                "width": 20.0,
                "height": 12.0,
                "weight": 1.2,
            },
            {
                "sku": "SKU-MUG-01",
                "name": "Ceramic Coffee Mug",
                "length": 12.0,
                "width": 10.0,
                "height": 10.0,
                "weight": 0.45,
            },
            {
                "sku": "SKU-LAPTOP-01",
                "name": "15-inch Laptop",
                "length": 38.0,
                "width": 26.0,
                "height": 3.0,
                "weight": 2.1,
            },
        ]

        created_products = 0
        for pdata in products_data:
            prod, created = Product.objects.update_or_create(
                sku=pdata["sku"],
                defaults=pdata
            )
            if created:
                created_products += 1

        self.stdout.write(self.style.SUCCESS(
            f"Successfully seeded demo data: {created_boxes} boxes created, {created_products} products created."
        ))
