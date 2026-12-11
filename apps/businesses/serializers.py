from rest_framework import serializers

from apps.businesses.models import Branch, Business, BusinessType, Currency, InvoiceSettings, TaxRate
from apps.core.services import seed_electronics_catalog, seed_pizza_catalog
from apps.core.restaurant_catalog import seed_restaurant_catalog


class BusinessSerializer(serializers.ModelSerializer):
    package = serializers.SerializerMethodField()

    class Meta:
        model = Business
        fields = (
            "id",
            "name",
            "legal_name",
            "email",
            "phone",
            "website",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
            "tax_number",
            "logo",
            "primary_color",
            "accent_color",
            "timezone",
            "date_format",
            "fiscal_year_start_month",
            "business_type",
            "is_active",
            "plan",
            "package",
            "price_checker_enabled",
            "price_checker_slug",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_active", "plan", "package", "created_at", "updated_at")

    def get_package(self, obj):
        from apps.businesses.plans import package_payload

        return package_payload(obj)

    def update(self, instance, validated):
        from apps.businesses.plans import has_feature

        if validated.get("price_checker_enabled") and not instance.price_checker_enabled:
            if not has_feature(instance.plan, "price_check"):
                raise serializers.ValidationError({
                    "price_checker_enabled": "The public price checker is included from the Business package (Rs 3,000/month)."
                })
        previous_type = instance.business_type
        business = super().update(instance, validated)
        if business.business_type == BusinessType.ELECTRONICS and previous_type != BusinessType.ELECTRONICS:
            seed_electronics_catalog(business)
        if business.business_type == BusinessType.PIZZA and previous_type != BusinessType.PIZZA:
            seed_pizza_catalog(business)
        if business.business_type == BusinessType.RESTAURANT:
            from apps.catalog.models import Product

            if previous_type != BusinessType.RESTAURANT or not Product.objects.filter(business=business, sku="BBQ-MALAI").exists():
                seed_restaurant_catalog(business)
        return business


class BranchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Branch
        fields = (
            "id",
            "name",
            "code",
            "phone",
            "email",
            "address",
            "city",
            "is_head_office",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_code(self, value):
        business = self.context["request"].user.business
        qs = Branch.objects.filter(business=business, code__iexact=value)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A branch with this code already exists.")
        return value.upper()


class CurrencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Currency
        fields = (
            "id",
            "code",
            "name",
            "symbol",
            "decimal_places",
            "exchange_rate",
            "is_base",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_code(self, value):
        return value.upper()


class TaxRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = TaxRate
        fields = (
            "id",
            "name",
            "code",
            "rate",
            "is_inclusive",
            "is_default",
            "is_active",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_code(self, value):
        return value.upper()


class InvoiceSettingsSerializer(serializers.ModelSerializer):
    preview_number = serializers.SerializerMethodField()

    class Meta:
        model = InvoiceSettings
        fields = (
            "id",
            "prefix",
            "next_number",
            "number_padding",
            "footer_note",
            "terms",
            "show_logo",
            "show_tax_breakdown",
            "show_cashier_name",
            "paper_size",
            "design",
            "preview_number",
            "updated_at",
        )
        read_only_fields = ("id", "updated_at")

    def validate_design(self, value):
        request = self.context.get("request")
        business = getattr(getattr(request, "user", None), "business", None)
        if not business or value == "classic":
            return value
        from apps.businesses.plans import has_feature

        if not has_feature(business.plan, "invoice_designs"):
            raise serializers.ValidationError(
                "Only the Classic invoice is included in your package. Business and Enterprise include every design."
            )
        return value

    def get_preview_number(self, obj):
        return f"{obj.prefix}-{str(obj.next_number).zfill(obj.number_padding)}"
