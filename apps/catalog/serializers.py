from decimal import Decimal

from django.db import transaction
from rest_framework import serializers

from apps.catalog.models import Brand, Category, Product, ProductVariant, Unit
from apps.inventory.engine import apply_movement
from apps.inventory.models import MovementType, StockLevel
from apps.core.branch import shop_branch


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "kind", "is_active", "product_count", "created_at")
        read_only_fields = ("id", "created_at")

    def validate(self, attrs):
        request = self.context.get("request")
        business = getattr(getattr(request, "user", None), "business", None)
        if (getattr(business, "business_type", "") or "").lower() != "restaurant":
            return attrs
        kind = attrs.get("kind", getattr(self.instance, "kind", Category.Kind.PRODUCT))
        if kind == Category.Kind.SERVICE:
            raise serializers.ValidationError({"kind": "A restaurant does not use service categories."})
        attrs["kind"] = Category.Kind.PRODUCT
        return attrs


class BrandSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Brand
        fields = ("id", "name", "is_active", "product_count", "created_at")
        read_only_fields = ("id", "created_at")


class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ("id", "name", "short_code", "is_active")
        read_only_fields = ("id",)


class VariantStockSerializer(serializers.ModelSerializer):
    branch_id = serializers.UUIDField(source="branch.id", read_only=True)
    branch_name = serializers.CharField(source="branch.name", read_only=True)
    is_low = serializers.SerializerMethodField()

    class Meta:
        model = StockLevel
        fields = ("branch_id", "branch_name", "quantity", "is_low")

    def get_is_low(self, obj):
        return obj.quantity < obj.variant.min_stock


class ProductVariantSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    total_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True, allow_null=True)
    stock_by_branch = VariantStockSerializer(source="stock_levels", many=True, read_only=True)
    opening_stock = serializers.ListField(child=serializers.DictField(), write_only=True, required=False)

    class Meta:
        model = ProductVariant
        fields = (
            "id",
            "product",
            "product_name",
            "name",
            "display_name",
            "sku",
            "barcode",
            "attributes",
            "cost_price",
            "selling_price",
            "min_stock",
            "pack_quantity",
            "pack_price",
            "pack_barcode",
            "carton_quantity",
            "carton_price",
            "carton_barcode",
            "size",
            "garment_type",
            "is_default",
            "is_active",
            "total_stock",
            "stock_by_branch",
            "opening_stock",
        )
        read_only_fields = ("id",)
        extra_kwargs = {"product": {"required": False}}

    def validate_sku(self, value):
        business = self.context["request"].user.business
        qs = ProductVariant.objects.filter(business=business, sku__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This item code is already used on another size or colour.")
        return value

    def create(self, validated):
        request = self.context["request"]
        opening = validated.pop("opening_stock", [])
        validated.pop("business", None)
        variant = ProductVariant.objects.create(business=request.user.business, **validated)
        _apply_opening(variant, opening, request.user)
        return variant

    def update(self, instance, validated):
        validated.pop("opening_stock", None)
        return super().update(instance, validated)


class VariantListSerializer(serializers.ModelSerializer):
    display_name = serializers.CharField(read_only=True)
    product_name = serializers.CharField(source="product.name", read_only=True)
    total_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True, allow_null=True)

    class Meta:
        model = ProductVariant
        fields = (
            "id",
            "product",
            "product_name",
            "name",
            "display_name",
            "sku",
            "barcode",
            "cost_price",
            "selling_price",
            "min_stock",
            "pack_quantity",
            "pack_price",
            "pack_barcode",
            "carton_quantity",
            "carton_price",
            "carton_barcode",
            "size",
            "garment_type",
            "is_default",
            "is_active",
            "total_stock",
        )
        read_only_fields = ("id",)


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    brand_name = serializers.CharField(source="brand.name", read_only=True)
    unit_code = serializers.CharField(source="unit.short_code", read_only=True)
    variant_count = serializers.IntegerField(read_only=True, allow_null=True)
    total_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True, allow_null=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "description",
            "image",
            "category",
            "category_name",
            "brand",
            "brand_name",
            "unit",
            "unit_code",
            "tax_rate",
            "sku",
            "barcode",
            "generic_name",
            "strength",
            "dosage_form",
            "batch_no",
            "expiry_date",
            "cost_price",
            "selling_price",
            "min_stock",
            "has_variants",
            "track_stock",
            "item_kind",
            "duration_minutes",
            "warranty_days",
            "is_active",
            "variant_count",
            "total_stock",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data.update(_retail_read(instance))
        return data


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    brand_name = serializers.CharField(source="brand.name", read_only=True)
    unit_code = serializers.CharField(source="unit.short_code", read_only=True)
    variant_count = serializers.IntegerField(read_only=True, allow_null=True)
    total_stock = serializers.DecimalField(max_digits=14, decimal_places=3, read_only=True, allow_null=True)
    variants = ProductVariantSerializer(many=True, required=False)
    opening_stock = serializers.ListField(child=serializers.DictField(), write_only=True, required=False)
    pack_quantity = serializers.DecimalField(max_digits=14, decimal_places=3, required=False, write_only=True)
    pack_price = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, write_only=True)
    pack_barcode = serializers.CharField(required=False, allow_blank=True, write_only=True)
    carton_quantity = serializers.DecimalField(max_digits=14, decimal_places=3, required=False, write_only=True)
    carton_price = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, write_only=True)
    carton_barcode = serializers.CharField(required=False, allow_blank=True, write_only=True)
    size = serializers.CharField(required=False, allow_blank=True, write_only=True)
    garment_type = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "description",
            "image",
            "category",
            "category_name",
            "brand",
            "brand_name",
            "unit",
            "unit_code",
            "tax_rate",
            "sku",
            "barcode",
            "generic_name",
            "strength",
            "dosage_form",
            "batch_no",
            "expiry_date",
            "cost_price",
            "selling_price",
            "min_stock",
            "has_variants",
            "track_stock",
            "item_kind",
            "duration_minutes",
            "warranty_days",
            "is_active",
            "variant_count",
            "total_stock",
            "variants",
            "opening_stock",
            "pack_quantity",
            "pack_price",
            "pack_barcode",
            "carton_quantity",
            "carton_price",
            "carton_barcode",
            "size",
            "garment_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

        extra_kwargs = {
            "sku": {"required": False, "allow_blank": True},
            "unit": {"required": False},
        }

    def validate_sku(self, value):
        if not value:
            return value
        business = self.context["request"].user.business
        qs = Product.objects.filter(business=business, sku__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("This item code is already used. Pick a different one.")
        return value

    def validate(self, attrs):
        kind = attrs.get("item_kind")
        if kind is None and self.instance:
            kind = self.instance.item_kind
        if kind is None:
            kind = Product.ItemKind.PRODUCT
        if kind == Product.ItemKind.SERVICE:
            attrs["item_kind"] = Product.ItemKind.SERVICE
            attrs["track_stock"] = False
            attrs["has_variants"] = False
            attrs["min_stock"] = 0
        business = self.context["request"].user.business
        if (getattr(business, "business_type", "") or "").lower() == "restaurant":
            if kind == Product.ItemKind.SERVICE:
                raise serializers.ValidationError({"item_kind": "A restaurant menu does not include services."})
            for key in ("pack_quantity", "pack_price", "carton_quantity", "carton_price"):
                if key in attrs:
                    attrs[key] = 0
            for key in ("pack_barcode", "carton_barcode"):
                if key in attrs:
                    attrs[key] = ""
        sku = (attrs.get("sku") if "sku" in attrs else (self.instance.sku if self.instance else "")) or ""
        sku = sku.strip()
        if not sku:
            if kind == Product.ItemKind.SERVICE:
                attrs["sku"] = _next_service_sku(self.context["request"].user.business)
            else:
                attrs["sku"] = _next_product_sku(self.context["request"].user.business)
        if not attrs.get("unit"):
            if self.instance:
                attrs.pop("unit", None)
            else:
                unit = _default_unit(self.context["request"].user.business)
                if not unit:
                    raise serializers.ValidationError({"unit": "No unit is available for this business."})
                attrs["unit"] = unit
        return attrs

    def validate_size(self, value):
        value = (value or "").strip().upper()
        if value in {"N.B", "NEWBORN", "NEW BORN"}:
            value = "NB"
        if value and value not in {"NB", "S", "M", "L", "XL", "XXL"}:
            raise serializers.ValidationError("Size must be NB, S, M, L, XL or XXL.")
        return value

    def validate_garment_type(self, value):
        value = (value or "").strip().lower()
        if value in {"eco", "economy"}:
            return "economy"
        if value == "jumbo":
            return "jumbo"
        if not value:
            return ""
        raise serializers.ValidationError("Type must be Economy or Jumbo.")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data.update(_retail_read(instance))
        return data

    @transaction.atomic
    def create(self, validated):
        request = self.context["request"]
        variants_data = validated.pop("variants", [])
        opening = validated.pop("opening_stock", [])
        sell = _pop_sell(validated)
        validated.pop("business", None)
        from apps.businesses.plans import assert_feature, assert_limit

        kind = validated.get("item_kind") or Product.ItemKind.PRODUCT
        if kind == Product.ItemKind.SERVICE:
            assert_feature(request.user.business, "services")
        else:
            assert_limit(request.user.business, "products")
        product = Product.objects.create(business=request.user.business, **validated)
        if product.has_variants:
            if not variants_data:
                raise serializers.ValidationError(
                    {"variants": "Add at least one variant (for example Small / Black)."}
                )
            for row in variants_data:
                row.pop("product", None)
                row_opening = row.pop("opening_stock", [])
                variant = ProductVariant.objects.create(
                    business=product.business,
                    product=product,
                    cost_price=row.get("cost_price", product.cost_price),
                    selling_price=row.get("selling_price", product.selling_price),
                    min_stock=row.get("min_stock", product.min_stock),
                    **{k: v for k, v in row.items() if k not in ("cost_price", "selling_price", "min_stock")},
                )
                _apply_opening(variant, row_opening, request.user)
        else:
            variant = ProductVariant.objects.create(
                business=product.business,
                product=product,
                name=product.name,
                sku=product.sku,
                barcode=product.barcode,
                cost_price=product.cost_price,
                selling_price=product.selling_price,
                min_stock=product.min_stock,
                is_default=True,
            )
            _apply_sell(variant, sell)
            _apply_opening(variant, opening, request.user)
        return product

    def update(self, instance, validated):
        kind = validated.get("item_kind", instance.item_kind)
        if kind == Product.ItemKind.SERVICE and instance.item_kind != Product.ItemKind.SERVICE:
            from apps.businesses.plans import assert_feature

            assert_feature(self.context["request"].user.business, "services")
        validated.pop("variants", None)
        validated.pop("opening_stock", None)
        sell = _pop_sell(validated) if _sell_sent(self.initial_data) else None
        product = super().update(instance, validated)
        if not product.has_variants:
            default = product.variants.filter(is_default=True).first() or product.variants.first()
            if default:
                default.sku = product.sku
                default.barcode = product.barcode
                default.cost_price = product.cost_price
                default.selling_price = product.selling_price
                default.min_stock = product.min_stock
                default.is_active = product.is_active
                if sell:
                    _apply_sell(default, sell, save=False)
                default.name = default.retail_label() or product.name
                default.save()
        return product


def _default_unit(business):
    return (
        Unit.objects.filter(business=business, short_code__iexact="pcs").first()
        or Unit.objects.filter(business=business).first()
    )


SELL_KEYS = (
    "pack_quantity",
    "pack_price",
    "pack_barcode",
    "carton_quantity",
    "carton_price",
    "carton_barcode",
    "size",
    "garment_type",
)


def _pop_sell(validated):
    return {key: validated.pop(key, None) for key in SELL_KEYS}


def _sell_sent(data):
    return any(key in data for key in SELL_KEYS)


def _apply_sell(variant, sell, save=True):
    if not sell:
        return
    decimals = {"pack_quantity", "pack_price", "carton_quantity", "carton_price"}
    texts = {"pack_barcode", "carton_barcode", "size", "garment_type"}
    fields = []
    for key in decimals:
        if sell.get(key) is not None:
            setattr(variant, key, sell[key] or 0)
            fields.append(key)
    for key in texts:
        if sell.get(key) is not None:
            setattr(variant, key, sell[key] or "")
            fields.append(key)
    label = variant.retail_label()
    if label or any(sell.get(key) is not None for key in ("size", "garment_type")):
        variant.name = label or variant.product.name
        attrs = dict(variant.attributes or {})
        if variant.size:
            attrs["Size"] = variant.size
        else:
            attrs.pop("Size", None)
        if variant.garment_type == "economy":
            attrs["Type"] = "Economy"
        elif variant.garment_type == "jumbo":
            attrs["Type"] = "Jumbo"
        else:
            attrs.pop("Type", None)
        variant.attributes = attrs
        fields.extend(["name", "attributes"])
    if save and fields:
        variant.save(update_fields=list(dict.fromkeys(fields)))


def _retail_read(product):
    variant = _default_variant(product)
    if not variant:
        return {
            "size": "",
            "garment_type": "",
            "pack_quantity": "0.000",
            "pack_price": "0.00",
            "pack_barcode": "",
            "carton_quantity": "0.000",
            "carton_price": "0.00",
            "carton_barcode": "",
        }
    return {
        "size": variant.size or "",
        "garment_type": variant.garment_type or "",
        "pack_quantity": f"{variant.pack_quantity:.3f}",
        "pack_price": f"{variant.pack_price:.2f}",
        "pack_barcode": variant.pack_barcode or "",
        "carton_quantity": f"{variant.carton_quantity:.3f}",
        "carton_price": f"{variant.carton_price:.2f}",
        "carton_barcode": variant.carton_barcode or "",
    }


def _default_variant(product):
    variants = list(product.variants.all())
    for row in variants:
        if row.is_default:
            return row
    return variants[0] if variants else None


def _next_product_sku(business):
    kind = (getattr(business, "business_type", "") or "").lower()
    prefix = "EL" if kind == "electronics" else "MED" if kind == "pharmacy" else "ITM"
    n = Product.objects.filter(business=business, item_kind=Product.ItemKind.PRODUCT).count() + 1
    while True:
        sku = f"{prefix}-{n:04d}"
        taken = Product.objects.filter(business=business, sku__iexact=sku).exists()
        if not taken:
            taken = ProductVariant.objects.filter(business=business, sku__iexact=sku).exists()
        if not taken:
            return sku
        n += 1


def _next_service_sku(business):
    n = Product.objects.filter(business=business, item_kind=Product.ItemKind.SERVICE).count() + 1
    while True:
        sku = f"SVC-{n:03d}"
        taken = Product.objects.filter(business=business, sku__iexact=sku).exists()
        if not taken:
            taken = ProductVariant.objects.filter(business=business, sku__iexact=sku).exists()
        if not taken:
            return sku
        n += 1


def _apply_opening(variant, rows, user):
    from apps.businesses.models import Branch

    if not variant.product.track_stock:
        return
    for row in rows or []:
        qty = Decimal(str(row.get("quantity") or 0))
        if qty <= 0:
            continue
        branch = None
        if row.get("branch"):
            branch = Branch.objects.filter(business=variant.business, pk=row.get("branch")).first()
        if not branch:
            branch = shop_branch(variant.business)
        if not branch:
            raise serializers.ValidationError({"opening_stock": "Shop is not set up."})
        apply_movement(
            variant=variant,
            branch=branch,
            movement_type=MovementType.STOCK_IN,
            quantity=qty,
            user=user,
            reason="Opening stock",
            reference_type="opening_stock",
            reference_id=variant.id,
            idempotency_key=f"opening:{variant.id}:{branch.id}",
        )
