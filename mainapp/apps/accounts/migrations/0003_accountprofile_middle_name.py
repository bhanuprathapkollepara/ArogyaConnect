from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0002_alter_accountprofile_location"),
    ]

    operations = [
        migrations.AddField(
            model_name="accountprofile",
            name="middle_name",
            field=models.CharField(blank=True, default="", max_length=150),
        ),
    ]
