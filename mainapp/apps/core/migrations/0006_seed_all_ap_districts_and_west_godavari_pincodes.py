from django.db import migrations


ANDHRA_PRADESH_DISTRICTS = (
    "Alluri Sitharama Raju",
    "Anakapalli",
    "Ananthapuramu",
    "Annamayya",
    "Bapatla",
    "Chittoor",
    "East Godavari",
    "Eluru",
    "Guntur",
    "Kakinada",
    "Konaseema",
    "Krishna",
    "Kurnool",
    "Nandyal",
    "NTR",
    "Palnadu",
    "Parvathipuram Manyam",
    "Prakasam",
    "Sri Potti Sriramulu Nellore",
    "Sri Sathya Sai",
    "Srikakulam",
    "Tirupati",
    "Visakhapatnam",
    "Vizianagaram",
    "West Godavari",
    "YSR Kadapa",
)

DISTRICT_PINCODES = {
    "Alluri Sitharama Raju": ("531024",),
    "Anakapalli": ("531001",),
    "Ananthapuramu": ("515001",),
    "Annamayya": ("516001",),
    "Bapatla": ("522101",),
    "Chittoor": ("517001",),
    "East Godavari": ("533001",),
    "Eluru": ("534001",),
    "Guntur": ("522002",),
    "Kakinada": ("533001",),
    "Konaseema": ("533201",),
    "Krishna": ("521001",),
    "Kurnool": ("518001",),
    "Nandyal": ("518501",),
    "NTR": ("520001",),
    "Palnadu": ("522616",),
    "Parvathipuram Manyam": ("535501",),
    "Prakasam": ("523001",),
    "Sri Potti Sriramulu Nellore": ("524001",),
    "Sri Sathya Sai": ("515201",),
    "Srikakulam": ("532001",),
    "Tirupati": ("517501",),
    "Visakhapatnam": ("530001",),
    "Vizianagaram": ("535001",),
    "West Godavari": (
        "534001", "534005", "534006", "534101", "534102", "534110",
        "534112", "534122", "534123", "534124", "534135", "534156",
        "534166", "534198", "534201", "534206", "534207", "534211",
        "534215", "534217", "534218", "534222", "534225", "534230",
        "534235", "534250", "534260", "534266", "534268", "534269",
        "534275", "534280", "534301", "534313", "534320", "534316",
        "534330", "534350", "534401", "534406", "534425", "534426",
        "534427", "534432", "534437", "534456", "534461", "534462",
        "534447", "534450", "534451", "534467", "534475", "534476",
        "534555", "534556", "534582", "534604", "534618", "534639",
    ),
    "YSR Kadapa": ("516001",),
}


def seed_ap_locations(apps, schema_editor):
    Country = apps.get_model("core", "Country")
    State = apps.get_model("core", "State")
    District = apps.get_model("core", "District")
    Pincode = apps.get_model("core", "Pincode")

    country, _ = Country.objects.get_or_create(name="India")
    state, _ = State.objects.get_or_create(country=country, name="Andhra Pradesh")

    for district_name in ANDHRA_PRADESH_DISTRICTS:
        district, _ = District.objects.get_or_create(state=state, name=district_name)
        for pincode_value in DISTRICT_PINCODES[district_name]:
            Pincode.objects.get_or_create(district=district, pincode=pincode_value)


def remove_added_ap_locations(apps, schema_editor):
    District = apps.get_model("core", "District")
    State = apps.get_model("core", "State")
    Pincode = apps.get_model("core", "Pincode")

    district_names = set(ANDHRA_PRADESH_DISTRICTS)
    districts = District.objects.filter(state__name="Andhra Pradesh", name__in=district_names)
    Pincode.objects.filter(district__in=districts).exclude(pincode="530001").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0005_seed_india_location_data"),
    ]

    operations = [
        migrations.RunPython(seed_ap_locations, remove_added_ap_locations),
    ]
