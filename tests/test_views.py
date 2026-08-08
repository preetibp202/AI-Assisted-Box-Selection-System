from django.test import TestCase, Client
from django.urls import reverse
from shipping.models import Box, Product

class UIViewTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.simulator_url = reverse('ui_simulator')

        Product.objects.create(
            sku="SKU-UI-01", name="UI Book",
            length=15.0, width=10.0, height=3.0, weight=0.5
        )
        Box.objects.create(
            code="BOX-UI-01", name="UI Box",
            internal_length=20.0, internal_width=15.0, internal_height=10.0,
            max_weight_capacity=5.0, cost=1.50, is_active=True
        )

    def test_simulator_ui_renders_correctly(self):
        """Test GET / renders index.html template with 200 OK and product context."""
        response = self.client.get(self.simulator_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'shipping/index.html')
        self.assertIn('products', response.context)
        self.assertIn('boxes', response.context)
        self.assertContains(response, "Box Selection System")
        self.assertContains(response, "UI Book")
