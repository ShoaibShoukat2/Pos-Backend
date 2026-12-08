from django.apps import AppConfig


class BusinessesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.businesses"
    label = "businesses"
    verbose_name = "Business & Setup"

    def ready(self):
        from apps.businesses.plans import install_plan_guard

        install_plan_guard()
