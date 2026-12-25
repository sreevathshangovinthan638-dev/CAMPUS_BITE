from django.urls import path
from django.contrib import admin
from rest_framework_simplejwt.views import TokenObtainPairView
from core.views import register, workspace

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/login", TokenObtainPairView.as_view()),
    path("api/register", register),
    path("api/work", workspace),
]
