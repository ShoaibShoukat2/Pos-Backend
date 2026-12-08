from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("businesses", "0009_business_subscription"),
    ]

    operations = [
        migrations.AddField(
            model_name="business",
            name="plan",
            field=models.CharField(
                choices=[
                    ("basic", "Basic · Rs 1,000"),
                    ("business", "Business · Rs 3,000"),
                    ("enterprise", "Enterprise · Rs 5,000"),
                ],
                default="enterprise",
                max_length=20,
            ),
        ),
    ]
