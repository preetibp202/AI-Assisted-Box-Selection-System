from django.test import TestCase
from shipping.engine.structures import Item, BoxCandidate
from shipping.engine.packer import BoxSelectionEngine


class BoxSelectionEngineTest(TestCase):
    def setUp(self):
        # Catalog of standard boxes for testing
        self.box_small = BoxCandidate(
            id="1", code="BOX-SMALL", name="Small Mailer",
            internal_length=20.0, internal_width=15.0, internal_height=10.0,
            max_weight_capacity=5.0, cost=1.50, is_active=True
        )
        self.box_medium = BoxCandidate(
            id="2", code="BOX-MEDIUM", name="Medium Standard",
            internal_length=35.0, internal_width=25.0, internal_height=20.0,
            max_weight_capacity=12.0, cost=3.00, is_active=True
        )
        self.box_large = BoxCandidate(
            id="3", code="BOX-LARGE", name="Large Heavy Duty",
            internal_length=50.0, internal_width=40.0, internal_height=30.0,
            max_weight_capacity=25.0, cost=5.50, is_active=True
        )
        # Box with tied cost to box_medium ($3.00) but larger internal volume
        self.box_medium_wide = BoxCandidate(
            id="4", code="BOX-MED-WIDE", name="Medium Wide",
            internal_length=40.0, internal_width=30.0, internal_height=20.0,
            max_weight_capacity=15.0, cost=3.00, is_active=True
        )
        self.all_boxes = [self.box_small, self.box_medium, self.box_large, self.box_medium_wide]

    def test_1_exact_dimension_fit(self):
        """Test item that exactly matches box internal dimensions."""
        exact_item = Item(
            id="I-1", name="Exact Fit Item",
            length=20.0, width=15.0, height=10.0, weight=2.0
        )
        result = BoxSelectionEngine.recommend_box([exact_item], [self.box_small])
        self.assertTrue(result.is_success)
        self.assertEqual(result.recommended_box.code, "BOX-SMALL")
        self.assertEqual(result.wasted_volume_cm3, 0.0)
        self.assertEqual(result.packing_efficiency_pct, 100.0)

    def test_2_fit_with_rotation(self):
        """Test item that fits only when rotated (e.g. 10x20x15 rotated to 20x15x10)."""
        rotated_item = Item(
            id="I-2", name="Rotated Item",
            length=10.0, width=20.0, height=15.0, weight=1.0  # Box is 20x15x10
        )
        result = BoxSelectionEngine.recommend_box([rotated_item], [self.box_small])
        self.assertTrue(result.is_success)
        self.assertEqual(result.recommended_box.code, "BOX-SMALL")

    def test_3_product_too_large(self):
        """Test product exceeding box dimensions in all 6 rotations."""
        oversized_item = Item(
            id="I-3", name="Oversized Item",
            length=25.0, width=16.0, height=12.0, weight=1.0  # Box small is 20x15x10
        )
        result = BoxSelectionEngine.recommend_box([oversized_item], [self.box_small])
        self.assertFalse(result.is_success)
        self.assertIsNone(result.recommended_box)
        self.assertIn("ITEM_TOO_LARGE", result.evaluations[0].rejection_reason)

    def test_4_overweight_order(self):
        """Test order volume fits inside box, but weight exceeds max capacity."""
        heavy_item = Item(
            id="I-4", name="Lead Weight",
            length=10.0, width=10.0, height=5.0, weight=8.0  # Box small max is 5.0 kg
        )
        result = BoxSelectionEngine.recommend_box([heavy_item], [self.box_small])
        self.assertFalse(result.is_success)
        self.assertIn("EXCEEDS_WEIGHT_CAPACITY", result.evaluations[0].rejection_reason)

    def test_5_multiple_suitable_boxes(self):
        """Test order fitting multiple boxes; engine evaluates and passes eligible boxes."""
        small_item = Item(
            id="I-5", name="Small Item",
            length=10.0, width=10.0, height=5.0, weight=1.0
        )
        result = BoxSelectionEngine.recommend_box([small_item], self.all_boxes)
        self.assertTrue(result.is_success)
        # 4 boxes evaluated, all fit
        self.assertEqual(len(result.evaluations), 4)
        eligible_boxes = [ev for ev in result.evaluations if ev.is_eligible]
        self.assertEqual(len(eligible_boxes), 4)

    def test_6_cheapest_suitable_box_selected(self):
        """Test cheapest suitable box ($1.50) is selected over more expensive fitting boxes ($3.00, $5.50)."""
        normal_item = Item(
            id="I-6", name="Normal Item",
            length=12.0, width=10.0, height=8.0, weight=1.5
        )
        result = BoxSelectionEngine.recommend_box([normal_item], self.all_boxes)
        self.assertTrue(result.is_success)
        self.assertEqual(result.recommended_box.code, "BOX-SMALL")
        self.assertEqual(result.recommended_box.cost, 1.50)

    def test_7_tighter_fitting_box_preferred_on_cost_tie(self):
        """When cost is tied ($3.00), box with less wasted volume is preferred (Tier 2 tie-breaker)."""
        medium_item = Item(
            id="I-7", name="Medium Item",
            length=30.0, width=20.0, height=15.0, weight=6.0
        )
        # Fits BOX-MEDIUM (35x25x20, vol=17500, cost=$3.00) and BOX-MED-WIDE (40x30x20, vol=24000, cost=$3.00)
        result = BoxSelectionEngine.recommend_box([medium_item], [self.box_medium, self.box_medium_wide])
        self.assertTrue(result.is_success)
        self.assertEqual(result.recommended_box.code, "BOX-MEDIUM")
        self.assertLess(result.wasted_volume_cm3, 10000.0)

    def test_8_no_suitable_box(self):
        """Test order exceeding capacity of all boxes returns clear result and explanations."""
        huge_item = Item(
            id="I-8", name="Huge Couch",
            length=200.0, width=100.0, height=100.0, weight=50.0
        )
        result = BoxSelectionEngine.recommend_box([huge_item], self.all_boxes)
        self.assertFalse(result.is_success)
        self.assertIsNone(result.recommended_box)
        self.assertIn("No suitable box found", result.explanation)
        self.assertEqual(len(result.evaluations), 4)

    def test_9_invalid_dimensions_raises_error(self):
        """Test item with 0 or negative length/width/height raises ValueError."""
        with self.assertRaises(ValueError):
            Item(id="I-9", name="Bad Dim Item", length=-5.0, width=10.0, height=5.0, weight=1.0)
        with self.assertRaises(ValueError):
            Item(id="I-9", name="Zero Dim Item", length=10.0, width=0.0, height=5.0, weight=1.0)

    def test_10_invalid_weight_raises_error(self):
        """Test item with negative or zero weight raises ValueError."""
        with self.assertRaises(ValueError):
            Item(id="I-10", name="Negative Weight", length=10.0, width=10.0, height=5.0, weight=-1.0)
        with self.assertRaises(ValueError):
            Item(id="I-10", name="Zero Weight", length=10.0, width=10.0, height=5.0, weight=0.0)
