from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from apps.users.views import LoginView

urlpatterns = [
    path("admin/", admin.site.urls),
    # Auth
    path("api/auth/login/", LoginView.as_view(), name="login"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Apps
    path("api/users/", include("apps.users.urls")),
    path("api/records/", include("apps.records.urls")),
    path("api/dashboard/", include("apps.dashboard.urls")),
]
