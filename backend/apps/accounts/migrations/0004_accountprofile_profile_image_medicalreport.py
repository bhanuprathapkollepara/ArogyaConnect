import django.db.models.deletion
from django.db import migrations, models

import apps.accounts.models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_accountprofile_middle_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="accountprofile",
            name="profile_image",
            field=models.ImageField(blank=True, null=True, upload_to=apps.accounts.models.profile_image_upload_to),
        ),
        migrations.CreateModel(
            name="MedicalReport",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(blank=True, max_length=150)),
                ("report_file", models.FileField(upload_to="documents/patients/medical_reports/")),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                (
                    "patient_profile",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="medical_reports",
                        to="accounts.accountprofile",
                    ),
                ),
            ],
            options={"ordering": ("-uploaded_at",)},
        ),
    ]
