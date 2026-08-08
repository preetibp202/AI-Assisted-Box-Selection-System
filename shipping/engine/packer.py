"""
Box Selection & 3D Packing Algorithm Engine

PACKING STRATEGY DOCUMENTATION:
--------------------------------
This engine implements a deterministic rule-based 3D Spatial Bin Packing Heuristic
combined with a 4-Tier Multi-Key Sorting Optimization strategy.

1. Feasibility Pre-Filters:
   - Weight Capacity: Total order weight must not exceed max_weight_capacity.
   - Usable Volume: Total order volume must not exceed box internal_volume.
   - Individual Fit: Every item must physically fit inside box boundaries in at least 1 of its 6 3D orientations.

2. 3D Spatial Coordinates & Rotational Packing Heuristic:
   - Items are expanded by quantity and sorted by volume descending.
   - Each item is tested across all 6 orthogonal 3D spatial rotations:
     (length, width, height), (length, height, width), (width, length, height),
     (width, height, length), (height, length, width), (height, width, length).
   - Items are placed into 3D box coordinates (x, y, z) using an Axis-Aligned Bounding Box (AABB)
     non-overlapping spatial allocation algorithm.

3. Documented Packing Assumptions & Limitations:
   - Assumes cuboid products and boxes.
   - Assumes items are rigid and orthogonal (placed parallel to box axes).
   - This 3D spatial coordinate packer avoids non-deterministic AI/ML approximations while guaranteeing
     exact geometric non-overlapping fit for standard ecommerce shipping scenarios.

4. Deterministic 4-Tier Sorting & Ranking Key:
   Eligible boxes are ranked deterministically by:
   - Tier 1: Monetary Cost (Ascending) - Lowest cost box wins.
   - Tier 2: Wasted Internal Volume (Ascending) - Minimizes void space / void fill.
   - Tier 3: Excess Weight Capacity Margin (Ascending) - Prefers tighter weight limits.
   - Tier 4: Box Code (Lexicographical Ascending) - Guarantees 100% reproducible tie-breaking.
"""

from typing import List, Tuple, Optional, Dict, Any
from .structures import Item, BoxCandidate, PackingEvaluation, RecommendationResult


class BoxSelectionEngine:
    """
    Core service responsible for calculating and recommending the most suitable box for an order.
    """

    @classmethod
    def recommend_box(cls, items: List[Item], boxes: List[BoxCandidate]) -> RecommendationResult:
        """
        Recommends the single most suitable box for the given list of order items from available boxes.
        """
        # Step 1: Input Validation
        if not items:
            raise ValueError("Order items list cannot be empty.")
        
        active_boxes = [b for b in boxes if b.is_active]
        if not active_boxes:
            raise ValueError("No active boxes available in catalog.")

        # Compute order totals
        total_order_weight = sum(item.total_weight for item in items)
        total_order_volume = sum(item.total_volume for item in items)

        evaluations: List[PackingEvaluation] = []
        eligible_candidates: List[Tuple[BoxCandidate, float, float]] = []

        # Step 2: Evaluate Each Box Candidate
        for box in active_boxes:
            # 2a. Weight Check
            if total_order_weight > box.max_weight_capacity:
                evaluations.append(PackingEvaluation(
                    box=box,
                    is_eligible=False,
                    rejection_reason=f"EXCEEDS_WEIGHT_CAPACITY: Total weight {total_order_weight:.2f} kg exceeds max capacity {box.max_weight_capacity:.2f} kg."
                ))
                continue

            # 2b. Individual Item Boundary Check (with 6 Rotations)
            item_too_large = False
            for item in items:
                fits_individually = any(
                    (d1 <= box.internal_length and d2 <= box.internal_width and d3 <= box.internal_height)
                    for (d1, d2, d3) in item.get_orientations()
                )
                if not fits_individually:
                    item_too_large = True
                    break
            
            if item_too_large:
                evaluations.append(PackingEvaluation(
                    box=box,
                    is_eligible=False,
                    rejection_reason=f"ITEM_TOO_LARGE: At least one item cannot fit inside box dimensions ({box.internal_length}x{box.internal_width}x{box.internal_height} cm) in any 3D rotation."
                ))
                continue

            # 2c. Total Volume Check
            if total_order_volume > box.internal_volume:
                evaluations.append(PackingEvaluation(
                    box=box,
                    is_eligible=False,
                    rejection_reason=f"EXCEEDS_VOLUME_CAPACITY: Total order volume {total_order_volume:.2f} cm³ exceeds box volume {box.internal_volume:.2f} cm³."
                ))
                continue


            # 2d. 3D Spatial Coordinate Non-Overlapping Packing Test
            if not cls._can_pack_3d_spatial(items, box):
                evaluations.append(PackingEvaluation(
                    box=box,
                    is_eligible=False,
                    rejection_reason="SPATIAL_PACKING_FAILED: Combined items cannot be geometrically packed inside box without spatial overlap."
                ))
                continue

            # Calculate ranking metrics for passing box
            wasted_volume = box.internal_volume - total_order_volume
            weight_margin = box.max_weight_capacity - total_order_weight
            efficiency_pct = (total_order_volume / box.internal_volume) * 100.0

            eval = PackingEvaluation(
                box=box,
                is_eligible=True,
                wasted_volume=round(wasted_volume, 2),
                weight_margin=round(weight_margin, 2),
                packing_efficiency_pct=round(efficiency_pct, 2)
            )
            evaluations.append(eval)
            eligible_candidates.append((box, wasted_volume, weight_margin))

        # Step 3: Check if any suitable box was found
        if not eligible_candidates:
            return RecommendationResult(
                is_success=False,
                recommended_box=None,
                total_order_weight=round(total_order_weight, 2),
                total_order_volume=round(total_order_volume, 2),
                wasted_volume_cm3=None,
                packing_efficiency_pct=None,
                explanation="No suitable box found. Order exceeds dimensions, weight capacities, or spatial fit of all active catalog boxes.",
                evaluations=evaluations
            )

        # Step 4: Sort Eligible Candidates Deterministically (Tier 1: Cost ASC, Tier 2: Wasted Volume ASC, Tier 3: Weight Margin ASC, Tier 4: Code ASC)
        eligible_candidates.sort(
            key=lambda entry: (
                entry[0].cost,                  # Tier 1: Lowest cost
                entry[1],                       # Tier 2: Lowest wasted volume
                entry[2],                       # Tier 3: Lowest excess weight margin
                entry[0].code                   # Tier 4: Deterministic code tie-breaker
            )
        )

        winning_box, best_wasted_volume, best_weight_margin = eligible_candidates[0]
        best_efficiency_pct = (total_order_volume / winning_box.internal_volume) * 100.0

        explanation = (
            f"Recommended '{winning_box.name}' [{winning_box.code}] at ${winning_box.cost:.2f}. "
            f"Fits order weight ({total_order_weight:.2f}/{winning_box.max_weight_capacity:.2f} kg) "
            f"and volume ({total_order_volume:.2f}/{winning_box.internal_volume:.2f} cm³) "
            f"with {best_efficiency_pct:.1f}% space efficiency."
        )

        return RecommendationResult(
            is_success=True,
            recommended_box=winning_box,
            total_order_weight=round(total_order_weight, 2),
            total_order_volume=round(total_order_volume, 2),
            wasted_volume_cm3=round(best_wasted_volume, 2),
            packing_efficiency_pct=round(best_efficiency_pct, 2),
            explanation=explanation,
            evaluations=evaluations
        )

    @classmethod
    def _can_pack_3d_spatial(cls, items: List[Item], box: BoxCandidate) -> bool:
        """
        Determines if a collection of items can be spatially packed inside a box
        without overlap using orthogonal 3D coordinates and rotational permutations.
        """
        # Expand items list by quantity
        expanded_items: List[Tuple[float, float, float]] = []
        for item in items:
            for _ in range(item.quantity):
                expanded_items.append((item.length, item.width, item.height))

        # Single item optimization
        if len(expanded_items) == 1:
            l, w, h = expanded_items[0]
            orientations = [
                (l, w, h), (l, h, w), (w, l, h),
                (w, h, l), (h, l, w), (h, w, l)
            ]
            return any(
                d1 <= box.internal_length and d2 <= box.internal_width and d3 <= box.internal_height
                for (d1, d2, d3) in orientations
            )

        # Sort expanded items by volume descending for better packing heuristic
        expanded_items.sort(key=lambda dims: dims[0] * dims[1] * dims[2], reverse=True)

        placed_boxes: List[Tuple[float, float, float, float, float, float]] = []  # (x, y, z, dx, dy, dz)

        def is_overlapping(box1, box2):
            x1, y1, z1, dx1, dy1, dz1 = box1
            x2, y2, z2, dx2, dy2, dz2 = box2
            if (x1 + dx1 <= x2 or x2 + dx2 <= x1 or
                y1 + dy1 <= y2 or y2 + dy2 <= y1 or
                z1 + dz1 <= z2 or z2 + dz2 <= z1):
                return False
            return True

        import time
        start_time = time.time()

        def pack_recursive(item_index: int) -> bool:
            if time.time() - start_time > 2.0:
                return False # Timeout to prevent DoS

            if item_index >= len(expanded_items):
                return True  # All items packed successfully

            l, w, h = expanded_items[item_index]
            orientations = list(dict.fromkeys([
                (l, w, h), (l, h, w), (w, l, h),
                (w, h, l), (h, l, w), (h, w, l)
            ]))

            # Generate potential coordinate points (origin (0,0,0) plus corners of existing placed boxes)
            possible_x = {0.0}
            possible_y = {0.0}
            possible_z = {0.0}
            for (px, py, pz, pdx, pdy, pdz) in placed_boxes:
                possible_x.add(px + pdx)
                possible_y.add(py + pdy)
                possible_z.add(pz + pdz)

            # Sort coordinates to prefer packing tight towards the origin (0,0,0)
            sorted_x = sorted([x for x in possible_x if x < box.internal_length])
            sorted_y = sorted([y for y in possible_y if y < box.internal_width])
            sorted_z = sorted([z for z in possible_z if z < box.internal_height])

            for (dx, dy, dz) in orientations:
                for x in sorted_x:
                    if x + dx > box.internal_length:
                        continue
                    for y in sorted_y:
                        if y + dy > box.internal_width:
                            continue
                        for z in sorted_z:
                            if z + dz > box.internal_height:
                                continue

                            candidate_placement = (x, y, z, dx, dy, dz)

                            # Collision check against previously placed items
                            collision = any(is_overlapping(candidate_placement, pb) for pb in placed_boxes)
                            if not collision:
                                placed_boxes.append(candidate_placement)
                                if pack_recursive(item_index + 1):
                                    return True
                                placed_boxes.pop()  # Backtrack
            
            return False

        return pack_recursive(0)
