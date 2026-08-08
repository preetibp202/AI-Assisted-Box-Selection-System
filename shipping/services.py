import json
from typing import List, Dict, Any, Tuple
from django.core.exceptions import ValidationError
from shipping.models import Box, Product, RecommendationAudit, Order
from shipping.engine.structures import Item, BoxCandidate, RecommendationResult
from shipping.engine.packer import BoxSelectionEngine


class RecommendationService:
    """
    Service layer integrating Django ORM models with the core BoxSelectionEngine.
    """

    @classmethod
    def get_active_box_candidates(cls) -> List[BoxCandidate]:
        """Fetch all active boxes from database as BoxCandidate engine instances."""
        db_boxes = Box.objects.filter(is_active=True)
        return [
            BoxCandidate(
                id=str(b.id),
                code=b.code,
                name=b.name,
                internal_length=b.internal_length,
                internal_width=b.internal_width,
                internal_height=b.internal_height,
                max_weight_capacity=b.max_weight_capacity,
                cost=float(b.cost),
                is_active=b.is_active
            )
            for b in db_boxes
        ]

    @classmethod
    def parse_items(cls, items_data: List[Dict[str, Any]]) -> List[Item]:
        """
        Parses and validates items payload, resolving product SKUs from DB if present
        or parsing raw dimension/weight inputs.
        """
        if not isinstance(items_data, list):
            raise ValueError("Payload field 'items' must be a list of product objects.")

        if not items_data:
            raise ValueError("Payload field 'items' list cannot be empty.")
            
        total_quantity = sum(int(entry.get('quantity', 1)) for entry in items_data if isinstance(entry, dict) and str(entry.get('quantity', 1)).isdigit())
        if total_quantity > 50:
            raise ValueError("Payload exceeds maximum allowed items (50) to prevent algorithmic denial of service.")

        parsed_items: List[Item] = []

        for idx, entry in enumerate(items_data):
            if not isinstance(entry, dict):
                raise ValueError(f"Item at index {idx} must be a JSON object.")

            quantity = entry.get('quantity', 1)
            try:
                quantity = int(quantity)
            except (ValueError, TypeError):
                raise ValueError(f"Item index {idx}: 'quantity' must be a positive integer.")
            
            if quantity < 1:
                raise ValueError(f"Item index {idx}: 'quantity' must be at least 1.")

            if 'sku' in entry and entry['sku']:
                sku = str(entry['sku']).strip()
                try:
                    product = Product.objects.get(sku=sku)
                    parsed_items.append(Item(
                        id=f"SKU-{product.sku}",
                        name=product.name,
                        length=product.length,
                        width=product.width,
                        height=product.height,
                        weight=product.weight,
                        quantity=quantity
                    ))
                    continue
                except Product.DoesNotExist:
                    raise ValueError(f"Item index {idx}: Product with SKU '{sku}' does not exist.")

            # Option B: Parse raw dimensions and weight
            name = str(entry.get('name', f"Item #{idx + 1}")).strip()
            
            required_fields = ['length', 'width', 'height', 'weight']
            missing = [f for f in required_fields if f not in entry or entry[f] is None]
            if missing:
                raise ValueError(f"Item index {idx} ('{name}'): missing required fields: {', '.join(missing)}.")

            try:
                length = float(entry['length'])
                width = float(entry['width'])
                height = float(entry['height'])
                weight = float(entry['weight'])
            except (ValueError, TypeError):
                raise ValueError(f"Item index {idx} ('{name}'): length, width, height, and weight must be numeric.")

            parsed_items.append(Item(
                id=f"ITEM-{idx + 1}",
                name=name,
                length=length,
                width=width,
                height=height,
                weight=weight,
                quantity=quantity
            ))

        return parsed_items

    @classmethod
    def recommend_for_payload(cls, payload: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
        """
        Executes box recommendation process for a given JSON request payload.
        Returns formatted API response dict and HTTP status code.
        """
        if not isinstance(payload, dict):
            return {"error": "Malformed JSON payload. Expected a JSON object."}, 400

        if 'items' not in payload:
            return {"error": "Missing required top-level field 'items'."}, 400

        try:
            items = cls.parse_items(payload['items'])
        except ValueError as ve:
            return {"error": str(ve)}, 400

        boxes = cls.get_active_box_candidates()
        if not boxes:
            return {"error": "No active shipping boxes exist in catalog."}, 500

        # Execute core packing engine logic
        result: RecommendationResult = BoxSelectionEngine.recommend_box(items, boxes)

        # Create Order and OrderItems
        import uuid
        order = Order.objects.create(
            order_number=f"API-{uuid.uuid4().hex[:8].upper()}",
            status='PACKED' if result.is_success else 'FAILED'
        )
        
        from shipping.models import OrderItem
        for item in items:
            # We only have Product if it was looked up by SKU. 
            # If it's a raw dimension, we must either create a dummy Product or bypass.
            # To bypass cleanly, we'll try to find a matching product or create a one-off.
            if item.id.startswith("SKU-"):
                product = Product.objects.get(sku=item.id[4:])
                OrderItem.objects.create(order=order, product=product, quantity=item.quantity)

        # Log audit record in database
        db_recommended_box = None
        if result.is_success and result.recommended_box:
            db_recommended_box = Box.objects.filter(code=result.recommended_box.code).first()

        RecommendationAudit.objects.create(
            order=order,
            recommended_box=db_recommended_box,
            is_success=result.is_success,
            total_cost=result.recommended_box.cost if result.recommended_box else None,
            wasted_volume=result.wasted_volume_cm3,
            packing_efficiency_pct=result.packing_efficiency_pct,
            notes=result.explanation
        )

        # Format clean response payload
        if not result.is_success:
            return {
                "status": "UNPACKABLE",
                "message": result.explanation,
                "order_summary": {
                    "total_weight_kg": result.total_order_weight,
                    "total_volume_cm3": result.total_order_volume,
                    "items_count": len(items)
                },
                "recommended_box": None,
                "evaluations": [
                    {
                        "box_code": ev.box.code,
                        "box_name": ev.box.name,
                        "is_eligible": ev.is_eligible,
                        "rejection_reason": ev.rejection_reason
                    }
                    for ev in result.evaluations
                ]
            }, 422

        box = result.recommended_box
        return {
            "status": "SUCCESS",
            "message": result.explanation,
            "order_summary": {
                "total_weight_kg": result.total_order_weight,
                "total_volume_cm3": result.total_order_volume,
                "items_count": len(items)
            },
            "recommended_box": {
                "code": box.code,
                "name": box.name,
                "cost": box.cost,
                "max_weight_capacity_kg": box.max_weight_capacity,
                "dimensions_cm": {
                    "internal_length": box.internal_length,
                    "internal_width": box.internal_width,
                    "internal_height": box.internal_height
                },
                "internal_volume_cm3": box.internal_volume,
                "wasted_volume_cm3": result.wasted_volume_cm3,
                "space_efficiency_pct": result.packing_efficiency_pct
            },
            "evaluations": [
                {
                    "box_code": ev.box.code,
                    "box_name": ev.box.name,
                    "is_eligible": ev.is_eligible,
                    "rejection_reason": ev.rejection_reason,
                    "wasted_volume_cm3": ev.wasted_volume,
                    "packing_efficiency_pct": ev.packing_efficiency_pct
                }
                for ev in result.evaluations
            ]
        }, 200
