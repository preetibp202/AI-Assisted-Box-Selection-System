from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError

class Product(models.Model):
    """
    Represents an ecommerce product with physical 3D dimensions and weight.
    """
    sku = models.CharField(max_length=64, unique=True, help_text="Unique Product Stock Keeping Unit (e.g. SKU-BOOK-01)")
    name = models.CharField(max_length=255, help_text="Product Display Name")
    length = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Length in centimeters (cm)"
    )
    width = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Width in centimeters (cm)"
    )
    height = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Height in centimeters (cm)"
    )
    weight = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Weight in kilograms (kg)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Product'
        verbose_name_plural = 'Products'

    def clean(self):
        """Ensure all dimensions and weight are strictly greater than zero."""
        errors = {}
        if self.length is not None and self.length <= 0:
            errors['length'] = 'Length must be greater than 0.'
        if self.width is not None and self.width <= 0:
            errors['width'] = 'Width must be greater than 0.'
        if self.height is not None and self.height <= 0:
            errors['height'] = 'Height must be greater than 0.'
        if self.weight is not None and self.weight <= 0:
            errors['weight'] = 'Weight must be greater than 0.'
        
        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def volume(self) -> float:
        """Calculates volume in cubic centimeters (cm³)."""
        return round(self.length * self.width * self.height, 2)

    def __str__(self) -> str:
        return f"{self.name} ({self.sku}) - {self.length}x{self.width}x{self.height} cm, {self.weight} kg"


class Box(models.Model):
    """
    Represents a shipping box in the warehouse catalog.
    """
    code = models.CharField(max_length=64, unique=True, help_text="Unique Box Code (e.g. BOX-SMALL)")
    name = models.CharField(max_length=255, help_text="Box Display Name")
    internal_length = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Internal Length in centimeters (cm)"
    )
    internal_width = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Internal Width in centimeters (cm)"
    )
    internal_height = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Internal Height in centimeters (cm)"
    )
    max_weight_capacity = models.FloatField(
        validators=[MinValueValidator(0.01)],
        help_text="Maximum Weight Capacity in kilograms (kg)"
    )
    cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.0)],
        help_text="Monetary cost of the box"
    )
    is_active = models.BooleanField(default=True, help_text="Is box available for packaging recommendations?")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['cost', 'code']
        verbose_name = 'Shipping Box'
        verbose_name_plural = 'Shipping Boxes'

    def clean(self):
        """Validate that all box internal dimensions and max weight are strictly positive."""
        errors = {}
        if self.internal_length is not None and self.internal_length <= 0:
            errors['internal_length'] = 'Internal length must be greater than 0.'
        if self.internal_width is not None and self.internal_width <= 0:
            errors['internal_width'] = 'Internal width must be greater than 0.'
        if self.internal_height is not None and self.internal_height <= 0:
            errors['internal_height'] = 'Internal height must be greater than 0.'
        if self.max_weight_capacity is not None and self.max_weight_capacity <= 0:
            errors['max_weight_capacity'] = 'Maximum weight capacity must be greater than 0.'
        if self.cost is not None and self.cost < 0:
            errors['cost'] = 'Cost cannot be negative.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def internal_volume(self) -> float:
        """Calculates internal usable volume in cubic centimeters (cm³)."""
        return round(self.internal_length * self.internal_width * self.internal_height, 2)

    def __str__(self) -> str:
        return f"{self.name} [{self.code}] - {self.internal_length}x{self.internal_width}x{self.internal_height} cm, Max {self.max_weight_capacity} kg, Cost: ${self.cost}"


class Order(models.Model):
    """
    Represents a customer order containing items to be packed.
    """
    STATUS_CHOICES = [
        ('PENDING', 'Pending Recommendation'),
        ('PACKED', 'Packed'),
        ('FAILED', 'Unpackable / Requires Manual Handling'),
    ]

    order_number = models.CharField(max_length=64, unique=True, help_text="Unique Order Number (e.g. ORD-2026-001)")
    status = models.CharField(max_length=32, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Order'
        verbose_name_plural = 'Orders'

    @property
    def total_weight(self) -> float:
        """Calculates total weight of all items in the order."""
        return round(sum(item.total_weight for item in self.items.all()), 2)

    @property
    def total_volume(self) -> float:
        """Calculates total volume of all items in the order."""
        return round(sum(item.total_volume for item in self.items.all()), 2)

    def __str__(self) -> str:
        return f"Order #{self.order_number} ({self.status})"


class OrderItem(models.Model):
    """
    Represents a line item within an order.
    """
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, help_text="Associated product")
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Quantity of item"
    )

    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def clean(self):
        if self.quantity is not None and self.quantity < 1:
            raise ValidationError({'quantity': 'Quantity must be at least 1.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def total_weight(self) -> float:
        return round(self.product.weight * self.quantity, 2)

    @property
    def total_volume(self) -> float:
        return round(self.product.volume * self.quantity, 2)

    def __str__(self) -> str:
        return f"{self.quantity}x {self.product.name} (Order #{self.order.order_number})"


class RecommendationAudit(models.Model):
    """
    Audit log recording box recommendation requests and algorithm outputs.
    """
    order = models.ForeignKey(Order, on_delete=models.SET_NULL, null=True, blank=True, related_name='recommendations')
    recommended_box = models.ForeignKey(Box, on_delete=models.SET_NULL, null=True, blank=True)
    is_success = models.BooleanField(default=True)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    wasted_volume = models.FloatField(null=True, blank=True, help_text="Unused volume in cm³")
    packing_efficiency_pct = models.FloatField(null=True, blank=True, help_text="Space efficiency %")
    notes = models.TextField(blank=True, help_text="Diagnostic output or failure rationale")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Recommendation Audit Log'
        verbose_name_plural = 'Recommendation Audit Logs'

    def __str__(self) -> str:
        box_str = self.recommended_box.code if self.recommended_box else "None"
        status_str = "SUCCESS" if self.is_success else "FAILED"
        return f"Audit #{self.id} - Order: {self.order_id} -> Box: {box_str} [{status_str}]"
