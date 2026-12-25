from django.contrib import admin
from django.apps import apps

for model in apps.get_app_config("core").get_models():
    admin.site.register(
        model,
        type(
            "Management",
            (admin.ModelAdmin,),
            {
                "list_display": [
                    f.name
                    for f in model._meta.fields
                    if f.name not in ("vectors", "body", "content")
                ]
            },
        ),
    )
