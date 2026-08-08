import json
from django.test import TestCase, Client
from django.urls import reverse
from shipping.models import Box, Product, RecommendationAudit

class RecommendationAPITestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.recommend_url = reverse('recommend_box_api')

        # Seed catalog boxes
        self.box_small = Box.objects.create(
            code="BOX-SML", name="Small Box",
            internal_length=20.0, internal_width=15.0, internal_height=10.0,
            max_weight_capacity=5.0, cost=1.50, is_active=True
        )
        self.box_large = Box.objects.create(
            code="BOX-LRG", name="Large Box",
            internal_length=50.0, internal_width=40.0, internal_height=30.0,
            max_weight_capacity=25.0, cost=5.00, is_active=True
        )

        # Seed catalog product
        self.product_book = Product.objects.create(
            sku="SKU-BOOK-01", name="Novel",
            length=15.0, width=10.0, height=3.0, weight=0.6
        )

    def test_1_successful_recommendation_raw_dimensions(self):
        """Test successful recommendation submitting raw item dimensions."""
        payload = {
            "items": [
                {
                    "name": "Custom Laptop",
                    "length": 18.0,
                    "width": 12.0,
                    "height": 5.0,
                    "weight": 2.0,
                    "quantity": 1
                }
            ]
        }
        response = self.client.post(
            self.recommend_url,
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["recommended_box"]["code"], "BOX-SML")
        self.assertEqual(float(data["recommended_box"]["cost"]), 1.50)
        self.assertTrue(RecommendationAudit.objects.filter(is_success=True).exists())

    def test_2_successful_recommendation_by_product_sku(self):
        """Test successful recommendation referencing a database product SKU."""
        payload = {
            "items": [
                {
                    "sku": "SKU-BOOK-01",
                    "quantity": 2
                }
            ]
        }
        response = self.client.post(
            self.recommend_url,
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["recommended_box"]["code"], "BOX-SML")

    def test_3_invalid_request_missing_fields_and_negative_values(self):
        """Test HTTP 400 validation error when fields are missing or values are non-positive."""
        # Missing weight
        bad_payload_1 = {
            "items": [
                {"name": "Bad Item", "length": 10.0, "width": 10.0, "height": 5.0}
            ]
        }
        resp1 = self.client.post(self.recommend_url, data=json.dumps(bad_payload_1), content_type="application/json")
        self.assertEqual(resp1.status_code, 400)
        self.assertIn("missing required fields", resp1.json()["error"])

        # Negative dimension
        bad_payload_2 = {
            "items": [
                {"name": "Negative Dim Item", "length": -10.0, "width": 10.0, "height": 5.0, "weight": 1.0}
            ]
        }
        resp2 = self.client.post(self.recommend_url, data=json.dumps(bad_payload_2), content_type="application/json")
        self.assertEqual(resp2.status_code, 400)
        self.assertIn("must be > 0", resp2.json()["error"])

    def test_4_no_suitable_box(self):
        """Test order exceeding capacity of all catalog boxes returns status UNPACKABLE."""
        payload = {
            "items": [
                {
                    "name": "Huge Sofa",
                    "length": 300.0,
                    "width": 100.0,
                    "height": 100.0,
                    "weight": 80.0
                }
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertEqual(data["status"], "UNPACKABLE")
        self.assertIsNone(data["recommended_box"])
        self.assertIn("No suitable box found", data["message"])

    def test_5_overweight_order(self):
        """Test order exceeding max weight capacity of small box forces large box or UNPACKABLE."""
        payload = {
            "items": [
                {
                    "name": "Heavy Anchor",
                    "length": 15.0,
                    "width": 10.0,
                    "height": 5.0,
                    "weight": 10.0  # Exceeds BOX-SML (5 kg), fits BOX-LRG (25 kg)
                }
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["recommended_box"]["code"], "BOX-LRG")

    def test_6_malformed_json_payload(self):
        """Test sending malformed non-JSON data returns HTTP 400."""
        response = self.client.post(
            self.recommend_url,
            data="NOT_A_JSON_STRING",
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Malformed JSON payload", response.json()["error"])
