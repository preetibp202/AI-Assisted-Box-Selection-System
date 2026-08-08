# Technical Specification: AI-Assisted Box Selection System

## 1. Executive Summary
The **AI-Assisted Box Selection System** is a deterministic, rule-based Django system designed to recommend the most cost-effective and dimensionally suitable shipping box for ecommerce orders. The system prioritizes exact geometric fit, rotational optimization, weight capacity compliance, and cost minimization without relying on non-deterministic AI/ML models.

---

## 2. Input Data Models & Representations

### 2.1 Product Representation
A product (or line item in an order) is represented by:
- `length` ($l$): Positive float in centimeters (cm), $l > 0$.
- `width` ($w$): Positive float in centimeters (cm), $w > 0$.
- `height` ($h$): Positive float in centimeters (cm), $h > 0$.
- `weight` ($m$): Positive float in kilograms (kg), $m > 0$.
- `quantity` ($q$): Positive integer count, $q \ge 1$.

**Derived Metrics:**
- Individual Item Volume: $v_{item} = l \times w \times h$
- Total Line Item Volume: $V_{line} = v_{item} \times q$
- Total Line Item Weight: $M_{line} = m \times q$

### 2.2 Box Representation
A shipping box in the catalog is represented by:
- `id` / `code`: Unique string identifier (e.g., `"BOX-SMALL"`, `"BOX-MED-01"`).
- `internal_length` ($L_B$): Positive float in centimeters (cm), $L_B > 0$.
- `internal_width` ($W_B$): Positive float in centimeters (cm), $W_B > 0$.
- `internal_height` ($H_B$): Positive float in centimeters (cm), $H_B > 0$.
- `max_weight_capacity` ($M_B$): Positive float in kilograms (kg), $M_B > 0$.
- `cost` ($C_B$): Non-negative float representing monetary cost, $C_B \ge 0$.
- `is_active`: Boolean flag indicating availability.

**Derived Metrics:**
- Box Internal Volume: $V_B = L_B \times W_B \times H_B$

---

## 3. Suitability & Constraint Evaluation

A box $B$ is defined as **suitable** for an order if and only if it satisfies all four mandatory constraints simultaneously:

```
Suitable(Box B, Order O) = Active(B) ∧ WeightFit(B, O) ∧ VolumeFit(B, O) ∧ Spatial3DFit(B, O)
```

### 3.1 Weight Capacity Check (`WeightFit`)
Let $M_{order} = \sum_{i \in Order} (m_i \times q_i)$ be the total weight of all items in the order.
```
WeightFit(B, O) = True  IF  M_order <= M_B  ELSE  False
```

### 3.2 Volume Feasibility Check (`VolumeFit`)
Let $V_{order} = \sum_{i \in Order} (l_i \times w_i \times h_i \times q_i)$ be the total combined volume of all items.
```
VolumeFit(B, O) = True  IF  V_order <= V_B  ELSE  False
```

### 3.3 Rotational & 3D Spatial Fit (`Spatial3DFit`)

#### Single Item Rotation Rule
A single 3D cuboid item with dimensions $(l, w, h)$ can be rotated into **6 distinct spatial orientations**:
1. $(l, w, h)$
2. $(l, h, w)$
3. $(w, l, h)$
4. $(w, h, l)$
5. $(h, l, w)$
6. $(h, w, l)$

For a single-item order, `Spatial3DFit` is satisfied if **at least one** orientation $(d_1, d_2, d_3)$ satisfies:
```
(d_1 <= L_B) AND (d_2 <= W_B) AND (d_3 <= H_B)
```

#### Multi-Item 3D Spatial Fit
For multi-item orders, items are evaluated using a 3D Bin Packing Algorithm:
- Items are tested for non-overlapping placement inside box dimensions $(L_B, W_B, H_B)$.
- Each item is permitted rotation across all 6 orthogonal orientations.
- If all items can be packed within the internal boundaries without overlapping, `Spatial3DFit` is `True`.

---

## 4. Deterministic Box Ranking & Selection Strategy

When multiple boxes are suitable for an order, the system selects the **single most suitable box** using a strict **Deterministic Multi-Tier Sort Key**:

| Priority Tier | Selection Metric | Optimization Goal | Mathematical Formula |
| :--- | :--- | :--- | :--- |
| **Tier 1 (Primary)** | Monetary Cost | **Minimize Cost** | $\min(C_B)$ |
| **Tier 2 (Secondary)** | Wasted Volume | **Minimize Void Space** | $\min(V_B - V_{order})$ |
| **Tier 3 (Tertiary)** | Weight Capacity Margin | **Minimize Excess Allowance** | $\min(M_B - M_{order})$ |
| **Tier 4 (Quaternary)**| Box Code | **Deterministic Tie-Breaker** | Lexicographical Order (`code` / `id`) |

### Sorting Key Formula
For candidate box $B$, calculate tuple:
$$K(B) = \left( C_B, \; (V_B - V_{order}), \; (M_B - M_{order}), \; \text{code}_B \right)$$

The recommended box $B^*$ is selected by:
$$B^* = \arg\min_{B \in \text{SuitableBoxes}} K(B)$$

This guarantees:
1. The customer/warehouse pays the absolute lowest box cost.
2. If two boxes cost the same, the box with less wasted space (less void fill required) is selected.
3. If cost and wasted space are identical, the box closer to the required weight limit is selected.
4. If all parameters match, sorting by box code ensures 100% reproducible/deterministic output.

---

## 5. Handling Unaccommodated & Edge Case Orders

### 5.1 No Single Box Fits
If no active box satisfies all constraints for the order:
1. The recommendation endpoint returns `status: "UNPACKABLE_SINGLE_BOX"`.
2. **Multi-Box Fallback**: The engine executes a Multi-Box Partitioning Strategy to find the minimum-cost combination of 2 or more boxes that fit the order items.
3. **Diagnostic Report**: The engine returns explicit failure reasons for rejected single boxes:
   - `EXCEEDS_WEIGHT_CAPACITY`: Total order weight exceeds box max capacity.
   - `EXCEEDS_VOLUME_CAPACITY`: Total order volume exceeds box volume.
   - `DIMENSIONAL_OVERSIZE`: At least one item cannot fit in any rotation.
   - `SPATIAL_PACKING_FAILED`: Combined items cannot be geometrically packed.

### 5.2 Invalid Input Handling
Strict request validation rules:
- **Non-positive dimensions/weights** ($l, w, h, m \le 0$): Return HTTP `400 Bad Request` with message `"Dimensions and weight must be greater than zero."`
- **Invalid quantities** ($q \le 0$ or non-integer): Return HTTP `400 Bad Request`.
- **Empty Order**: Return HTTP `400 Bad Request` with message `"Order must contain at least one item."`
- **Missing Required Fields**: Return HTTP `400 Bad Request` detailing missing field names.

---

## 6. Recommendation Engine Pseudocode

```python
FUNCTION RecommendBox(order_items, available_boxes):
    // Step 1: Input Validation
    IF order_items IS EMPTY:
        RAISE ValidationError("Order must contain at least one item.")
    
    FOR EACH item IN order_items:
        IF item.length <= 0 OR item.width <= 0 OR item.height <= 0 OR item.weight <= 0 OR item.quantity <= 0:
            RAISE ValidationError("Dimensions, weight, and quantity must be positive numbers.")

    // Step 2: Calculate Order Totals
    total_order_weight = SUM(item.weight * item.quantity FOR item IN order_items)
    total_order_volume = SUM(item.length * item.width * item.height * item.quantity FOR item IN order_items)

    suitable_boxes = []

    // Step 3: Evaluate Candidate Boxes
    FOR EACH box IN available_boxes WHERE box.is_active IS True:
        // Weight check
        IF total_order_weight > box.max_weight_capacity:
            CONTINUE  // Overweight

        // Volume check
        box_volume = box.internal_length * box.internal_width * box.internal_height
        IF total_order_volume > box_volume:
            CONTINUE  // Over volume

        // 3D Spatial Fit check with rotations
        IF NOT CanPack3DSpatially(order_items, box):
            CONTINUE  // Geometrically unpackable

        // Calculate metrics for ranking
        wasted_volume = box_volume - total_order_volume
        weight_margin = box.max_weight_capacity - total_order_weight

        suitable_boxes.APPEND({
            "box": box,
            "cost": box.cost,
            "wasted_volume": wasted_volume,
            "weight_margin": weight_margin,
            "code": box.code
        })

    // Step 4: No single box fits
    IF suitable_boxes IS EMPTY:
        RETURN ExecuteMultiBoxFallback(order_items, available_boxes)

    // Step 5: Sort deterministically by Tiered Multi-Key
    SORT suitable_boxes BY (cost ASC, wasted_volume ASC, weight_margin ASC, code ASC)

    // Step 6: Return Best Recommendation
    best_candidate = suitable_boxes[0]
    RETURN {
        "status": "SUCCESS",
        "recommended_box": best_candidate.box,
        "total_cost": best_candidate.cost,
        "wasted_volume_cm3": best_candidate.wasted_volume,
        "packing_efficiency_pct": (total_order_volume / box_volume) * 100
    }
```
