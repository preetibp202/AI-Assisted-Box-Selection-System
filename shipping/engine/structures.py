from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional

@dataclass
class Item:
    """
    Represents an item or product to be packed into a box.
    """
    id: str
    name: str
    length: float  # cm
    width: float   # cm
    height: float  # cm
    weight: float  # kg
    quantity: int = 1

    def __post_init__(self):
        if self.length <= 0 or self.width <= 0 or self.height <= 0:
            raise ValueError(f"Invalid dimensions for item '{self.name}' ({self.id}): ({self.length}, {self.width}, {self.height}). Dimensions must be > 0.")
        if self.weight <= 0:
            raise ValueError(f"Invalid weight for item '{self.name}' ({self.id}): {self.weight} kg. Weight must be > 0.")
        if self.quantity < 1:
            raise ValueError(f"Invalid quantity for item '{self.name}' ({self.id}): {self.quantity}. Quantity must be >= 1.")

    @property
    def unit_volume(self) -> float:
        """Volume of a single unit in cm³."""
        return self.length * self.width * self.height

    @property
    def total_volume(self) -> float:
        """Total volume for all units in cm³."""
        return self.unit_volume * self.quantity

    @property
    def total_weight(self) -> float:
        """Total weight for all units in kg."""
        return self.weight * self.quantity

    def get_orientations(self) -> List[Tuple[float, float, float]]:
        """
        Returns all 6 distinct orthogonal 3D spatial orientations (length, width, height permutations).
        """
        l, w, h = self.length, self.width, self.height
        orientations = [
            (l, w, h),
            (l, h, w),
            (w, l, h),
            (w, h, l),
            (h, l, w),
            (h, w, l),
        ]
        # Remove duplicate permutations if item has symmetric dimensions
        return list(dict.fromkeys(orientations))


@dataclass
class BoxCandidate:
    """
    Represents a candidate box evaluated by the packing engine.
    """
    id: str
    code: str
    name: str
    internal_length: float  # cm
    internal_width: float   # cm
    internal_height: float  # cm
    max_weight_capacity: float  # kg
    cost: float  # monetary cost
    is_active: bool = True

    def __post_init__(self):
        if self.internal_length <= 0 or self.internal_width <= 0 or self.internal_height <= 0:
            raise ValueError(f"Invalid internal dimensions for box '{self.code}': ({self.internal_length}, {self.internal_width}, {self.internal_height}). Dimensions must be > 0.")
        if self.max_weight_capacity <= 0:
            raise ValueError(f"Invalid max weight capacity for box '{self.code}': {self.max_weight_capacity} kg. Must be > 0.")
        if self.cost < 0:
            raise ValueError(f"Invalid cost for box '{self.code}': ${self.cost}. Cost cannot be negative.")

    @property
    def internal_volume(self) -> float:
        """Total internal usable volume in cm³."""
        return self.internal_length * self.internal_width * self.internal_height


@dataclass
class PackingEvaluation:
    """
    Evaluation details for a specific box candidate.
    """
    box: BoxCandidate
    is_eligible: bool
    rejection_reason: Optional[str] = None
    wasted_volume: Optional[float] = None
    weight_margin: Optional[float] = None
    packing_efficiency_pct: Optional[float] = None


@dataclass
class RecommendationResult:
    """
    Complete result returned by the BoxSelectionEngine.
    """
    is_success: bool
    recommended_box: Optional[BoxCandidate]
    total_order_weight: float
    total_order_volume: float
    wasted_volume_cm3: Optional[float]
    packing_efficiency_pct: Optional[float]
    explanation: str
    evaluations: List[PackingEvaluation] = field(default_factory=list)
