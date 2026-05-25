from django.contrib import admin
from django.urls import include, path

from workshops.views import FrontendAppView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("workshops.urls")),
    path("", FrontendAppView.as_view(), name="home"),
]
