from django.db import models

from apps.core.models import BusinessScopedManager, TimeStampedModel


class Category(TimeStampedModel):
    class Kind(models.TextChoices):
        PRODUCT = "product", "Product"
        SERVICE = "service", "Service"

    business = models.ForeignKey(
        "businesses.Business",
        on_delete=models.CASCADE,
        related_name="categories",
    )
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.PRODUCT)
    is_active = models.BooleanField(default=True)

    objects = BusinessScopedManager()

    class Meta:
        unique_together = ("business", "name")
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Brand(TimeStampedModel):
    business = models.ForeignKey(
        "businesses.Business",
        on_delete=models.CASCADE,
        related_name="brands",
    )
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)

    objects = BusinessScopedManager()

    class Meta:
        unique_together = ("business", "name")
        ordering = ["name"]

    def __str__(self):
        return self.name


class Unit(TimeStampedModel):
    business = models.ForeignKey(
        "businesses.Business",
        on_delete=models.CASCADE,
        related_name="units",
    )
    name = models.CharField(max_length=60)
    short_code = models.CharField(max_length=12)
    is_active = models.BooleanField(default=True)

    objects = BusinessScopedManager()

    class Meta:
        unique_together = ("business", "short_code")
        ordering = ["name"]

    def __str__(self):
        return self.short_code


class Product(TimeStampedModel):
    class ItemKind(models.TextChoices):
        PRODUCT = "product", "Product"
        SERVICE = "service", "Service"

    business = models.ForeignKey(
        "businesses.Business",
        on_delete=models.CASCADE,
        related_name="products",
    )
    name = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True)
    item_kind = models.CharField(max_length=20, choices=ItemKind.choices, default=ItemKind.PRODUCT)
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    unit = models.ForeignKey(
        Unit,
        on_delete=models.PROTECT,
        related_name="products",
    )
    tax_rate = models.ForeignKey(
        "businesses.TaxRate",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products",
    )
    sku = models.CharField(max_length=60)
    barcode = models.CharField(max_length=80, blank=True)
    generic_name = models.CharField(max_length=180, blank=True)
    strength = models.CharField(max_length=60, blank=True)
    dosage_form = models.CharField(max_length=40, blank=True)
    batch_no = models.CharField(max_length=60, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    cost_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    min_stock = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    has_variants = models.BooleanField(default=False)
    track_stock = models.BooleanField(default=True)
    duration_minutes = models.PositiveIntegerField(default=0)
    warranty_days = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    objects = BusinessScopedManager()

    class Meta:
        unique_together = ("business", "sku")
        ordering = ["name"]
        indexes = [
            models.Index(fields=["business", "is_active"], name="prd_biz_active_idx"),
            models.Index(fields=["business", "name"], name="prd_biz_name_idx"),
            models.Index(fields=["business", "item_kind"], name="prd_biz_kind_idx"),
            models.Index(fields=["barcode"], name="prd_barcode_idx"),
        ]

    def __str__(self):
        return self.name


class ProductVariant(TimeStampedModel):
    business = models.ForeignKey(
        "businesses.Business",
        on_delete=models.CASCADE,
        related_name="variants",
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    name = models.CharField(max_length=180, blank=True)
    sku = models.CharField(max_length=80)
    barcode = models.CharField(max_length=80, blank=True)
    attributes = models.JSONField(default=dict, blank=True)
    cost_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    selling_price = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    min_stock = models.DecimalField(max_digits=14, decimal_places=3, default=0)
    # ── Pack / Box pricing ────────────────────────────────────────────────────
    # e.g. pack_quantity=10 means 1 box = 10 strips
    # pack_price=450 means the full box sells for Rs 450 (cheaper than 10 × unit)
    pack_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0,
        help_text="Units per box/pack. 0 = no pack pricing.",
    )
    pack_price = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        help_text="Price for the full box/pack. 0 = no pack pricing.",
    )
    pack_barcode = models.CharField(
        max_length=80, blank=True,
        help_text="Barcode on the box (if different from unit barcode).",
    )
    carton_quantity = models.DecimalField(
        max_digits=14, decimal_places=3, default=0,
        help_text="Pieces in one carton (cotton). 0 = no carton pricing.",
    )
    carton_price = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        help_text="Price for one full carton. 0 = no carton pricing.",
    )
    carton_barcode = models.CharField(max_length=80, blank=True)
    size = models.CharField(max_length=8, blank=True)
    garment_type = models.CharField(max_length=20, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    objects = BusinessScopedManager()

    class Meta:
        unique_together = ("business", "sku")
        ordering = ["product__name", "name", "sku"]
        indexes = [
            models.Index(fields=["business", "is_active"], name="var_biz_active_idx"),
            models.Index(fields=["barcode"], name="var_barcode_idx"),
            models.Index(fields=["product", "is_active"], name="var_prd_active_idx"),
        ]

    def __str__(self):
        return self.display_name

    def retail_label(self):
        parts = []
        if self.size:
            parts.append(self.size)
        if self.garment_type == "economy":
            parts.append("Economy")
        elif self.garment_type == "jumbo":
            parts.append("Jumbo")
        return " · ".join(parts)

    @property
    def display_name(self):
        label = self.retail_label()
        if label:
            return label
        if self.name:
            return self.name
        if self.attributes:
            return " / ".join(str(v) for v in self.attributes.values())
        return self.product.name

    def save(self, *args, **kwargs):
        if self.product_id and not self.business_id:
            self.business_id = self.product.business_id
        if not self.name and self.attributes:
            self.name = " / ".join(str(v) for v in self.attributes.values())
        if not self.name:
            self.name = self.product.name
        super().save(*args, **kwargs)
