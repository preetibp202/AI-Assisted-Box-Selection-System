from django.test import TestCase
from django.core.exceptions import ValidationError
from shipping.models import Product, Box, Order, OrderItem, RecommendationAudit

class ProductModelTest(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            sku="SKU-TEST-01",
            name="Test Product",
            length=10.0,
            width=5.0,
            height=4.0,
            weight=0.5
        )

    def test_product_creation_and_volume(self):
        self.assertEqual(self.product.volume, 200.0)
        self.assertIn("Test Product", str(self.product))

    def test_invalid_negative_dimensions_raise_validation_error(self):
        invalid_product = Product(
            sku="SKU-BAD-01",
            name="Bad Product",
            length=-10.0,
            width=0.0,
            height=4.0,
            weight=-0.5
        )
        with self.assertRaises(ValidationError):
            invalid_product.full_clean()

class BoxModelTest(TestCase):
    def setUp(self):
        self.box = Box.objects.create(
            code="BOX-TEST-01",
            name="Test Box",
            internal_length=30.0,
            internal_width=20.0,
            internal_height=15.0,
            max_weight_capacity=10.0,
            cost=2.50,
            is_active=True
        )

    def test_box_volume_and_str(self):
        self.assertEqual(self.box.internal_volume, 9000.0)
        self.assertIn("BOX-TEST-01", str(self.box))

    def test_invalid_box_cost_and_capacity(self):
        invalid_box = Box(
            code="BOX-BAD-01",
            name="Bad Box",
            internal_length=10.0,
            internal_width=10.0,
            internal_height=10.0,
            max_weight_capacity=-5.0,
            cost=-1.0
        )
        with self.assertRaises(ValidationError):
            invalid_box.full_clean()

class OrderModelTest(TestCase):
    def setUp(self):
        self.p1 = Product.objects.create(
            sku="SKU-A", name="Item A", length=10, width=10, height=10, weight=1.0
        )
        self.p2 = Product.objects.create(
            sku="SKU-B", name="Item B", length=20, width=10, height=5, weight=2.0
        )
        self.order = Order.objects.create(order_number="ORD-100")
        OrderItem.objects.create(order=self.order, product=self.p1, quantity=2)
        OrderItem.objects.create(order=self.order, product=self.p2, quantity=1)

    def test_order_total_weight_and_volume(self):
        # Weight: (1.0 * 2) + (2.0 * 1) = 4.0 kg
        self.assertEqual(self.order.total_weight, 4.0)
        # Volume: (1000 * 2) + (1000 * 1) = 3000 cm³
        self.assertEqual(self.order.total_volume, 3000.0)
        self.assertIn("ORD-100", str(self.order))

    def test_invalid_order_item_quantity(self):
        item = OrderItem(order=self.order, product=self.p1, quantity=0)
        with self.assertRaises(ValidationError):
            item.full_clean()
