import json
from django.test import TestCase, Client
from django.urls import reverse
from shipping.models import Box, Product
from shipping.engine.structures import Item, BoxCandidate
from shipping.engine.packer import BoxSelectionEngine
from shipping.services import RecommendationService


class EdgeCasesTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.recommend_url = reverse('recommend_box_api')

        # Setup catalog boxes
        self.box_a = Box.objects.create(
            code="BOX-ALPHA", name="Box Alpha",
            internal_length=30.0, internal_width=20.0, internal_height=15.0,
            max_weight_capacity=10.0, cost=3.00, is_active=True
        )
        self.box_b = Box.objects.create(
            code="BOX-BETA", name="Box Beta",
            internal_length=30.0, internal_width=20.0, internal_height=15.0,
            max_weight_capacity=10.0, cost=3.00, is_active=True
        )
        self.box_large = Box.objects.create(
            code="BOX-GAMMA", name="Box Gamma",
            internal_length=40.0, internal_width=30.0, internal_height=20.0,
            max_weight_capacity=10.0, cost=3.00, is_active=True
        )

    def test_edge_1_zero_quantity_rejected(self):
        """Test submitting item with quantity 0 returns HTTP 400 validation error."""
        payload = {
            "items": [
                {"name": "Zero Qty Book", "length": 10.0, "width": 10.0, "height": 5.0, "weight": 0.5, "quantity": 0}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("quantity", response.json()["error"].lower())

    def test_edge_2_negative_quantity_rejected(self):
        """Test submitting item with negative quantity returns HTTP 400 validation error."""
        payload = {
            "items": [
                {"name": "Neg Qty Book", "length": 10.0, "width": 10.0, "height": 5.0, "weight": 0.5, "quantity": -2}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("quantity", response.json()["error"].lower())

    def test_edge_3_very_large_dimensions(self):
        """Test item with extreme dimensions (1,000,000 cm) is correctly reported as UNPACKABLE."""
        payload = {
            "items": [
                {"name": "Skyscraper Beam", "length": 1000000.0, "width": 500.0, "height": 500.0, "weight": 50.0, "quantity": 1}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["status"], "UNPACKABLE")

    def test_edge_4_very_large_weight(self):
        """Test item with extreme weight (1,000,000 kg) is correctly reported as UNPACKABLE."""
        payload = {
            "items": [
                {"name": "Neutron Core", "length": 10.0, "width": 10.0, "height": 5.0, "weight": 1000000.0, "quantity": 1}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 422)
        self.assertEqual(response.json()["status"], "UNPACKABLE")

    def test_edge_5_equal_cost_boxes_tie_breaker_by_wasted_volume(self):
        """Two boxes cost $3.00, but Box Alpha (vol=9000) has less wasted volume than Box Gamma (vol=24000)."""
        payload = {
            "items": [
                {"name": "Medium Item", "length": 25.0, "width": 15.0, "height": 10.0, "weight": 2.0, "quantity": 1}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["recommended_box"]["code"], "BOX-ALPHA")

    def test_edge_6_equal_fit_boxes_tie_breaker_by_box_code(self):
        """Box Alpha and Box Beta have identical cost ($3.00), capacity, and volume; tie-breaker ranks BOX-ALPHA first."""
        payload = {
            "items": [
                {"name": "Standard Item", "length": 15.0, "width": 10.0, "height": 5.0, "weight": 1.0, "quantity": 1}
            ]
        }
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "SUCCESS")
        self.assertEqual(data["recommended_box"]["code"], "BOX-ALPHA")

    def test_edge_7_empty_order_rejected(self):
        """Test submitting empty items list returns HTTP 400 validation error."""
        payload = {"items": []}
        response = self.client.post(self.recommend_url, data=json.dumps(payload), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("cannot be empty", response.json()["error"].lower())

    def test_edge_8_algorithm_determinism_100_runs(self):
        """Test running box selection 100 consecutive times on identical payload produces 100% identical outputs."""
        item = Item(id="DET-1", name="Deterministic Item", length=20.0, width=15.0, height=10.0, weight=2.0, quantity=2)
        candidate_boxes = RecommendationService.get_active_box_candidates()

        first_run = BoxSelectionEngine.recommend_box([item], candidate_boxes)
        first_winner = first_run.recommended_box.code

        for i in range(99):
            subsequent_run = BoxSelectionEngine.recommend_box([item], candidate_boxes)
            self.assertEqual(subsequent_run.recommended_box.code, first_winner)
            self.assertEqual(subsequent_run.total_order_volume, first_run.total_order_volume)
            self.assertEqual(subsequent_run.total_order_weight, first_run.total_order_weight)
