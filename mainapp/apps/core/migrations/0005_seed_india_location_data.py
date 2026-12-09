from django.db import migrations


LOCATION_DATA = {
    "Andhra Pradesh": [("Visakhapatnam", "530001")],
    "Arunachal Pradesh": [("Papum Pare", "791110")],
    "Assam": [("Kamrup Metropolitan", "781001")],
    "Bihar": [("Patna", "800001")],
    "Chhattisgarh": [("Raipur", "492001")],
    "Goa": [("North Goa", "403001")],
    "Gujarat": [("Ahmedabad", "380001")],
    "Haryana": [("Gurugram", "122001")],
    "Himachal Pradesh": [("Shimla", "171001")],
    "Jharkhand": [("Ranchi", "834001")],
    "Karnataka": [("Bengaluru Urban", "560001")],
    "Kerala": [("Thiruvananthapuram", "695001")],
    "Madhya Pradesh": [("Bhopal", "462001")],
    "Maharashtra": [("Mumbai", "400001")],
    "Manipur": [("Imphal West", "795001")],
    "Meghalaya": [("East Khasi Hills", "793001")],
    "Mizoram": [("Aizawl", "796001")],
    "Nagaland": [("Kohima", "797001")],
    "Odisha": [("Khordha", "751001")],
    "Punjab": [("Ludhiana", "141001")],
    "Rajasthan": [("Jaipur", "302001")],
    "Sikkim": [("East Sikkim", "737101")],
    "Tamil Nadu": [("Chennai", "600001")],
    "Telangana": [("Hyderabad", "500001")],
    "Tripura": [("West Tripura", "799001")],
    "Uttar Pradesh": [("Lucknow", "226001")],
    "Uttarakhand": [("Dehradun", "248001")],
    "West Bengal": [("Kolkata", "700001")],
    "Andaman and Nicobar Islands": [("South Andaman", "744101")],
    "Chandigarh": [("Chandigarh", "160017")],
    "Dadra and Nagar Haveli and Daman and Diu": [("Daman", "396210")],
    "Delhi": [("New Delhi", "110001")],
    "Jammu and Kashmir": [("Srinagar", "190001")],
    "Ladakh": [("Leh", "194101")],
    "Lakshadweep": [("Lakshadweep", "682551")],
    "Puducherry": [("Puducherry", "605001")],
}


def seed_locations(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    State = apps.get_model("core", "State")
    District = apps.get_model("core", "District")
    Pincode = apps.get_model("core", "Pincode")

    country, _ = Country.objects.get_or_create(name="India")
    for state_name, districts in LOCATION_DATA.items():
        state, _ = State.objects.get_or_create(country=country, name=state_name)
        for district_name, pincode_value in districts:
            district, _ = District.objects.get_or_create(state=state, name=district_name)
            Pincode.objects.get_or_create(district=district, pincode=pincode_value)


def remove_locations(apps, schema_editor):
    Pincode = apps.get_model("core", "Pincode")
    District = apps.get_model("core", "District")
    State = apps.get_model("core", "State")
    Country = apps.get_model("core", "Country")

    Pincode.objects.filter(district__state__country__name="India").delete()
    District.objects.filter(state__country__name="India").delete()
    State.objects.filter(country__name="India").delete()
    Country.objects.filter(name="India").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0004_remove_pincode_city_district_pincode_district_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_locations, remove_locations),
    ]
