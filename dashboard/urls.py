from django.urls import path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from dashboard.views.lab import LabViewSet
from dashboard.views.service import ServiceViewSet
from dashboard.views.service_request import ServiceRequestViewSet

router = DefaultRouter()
router.register("services", ServiceViewSet, basename="service")
router.register("labs", LabViewSet, basename="labs")
router.register("service-requests", ServiceRequestViewSet, basename="service_request")

urlpatterns = router.urls + [
    path("schema/", SpectacularAPIView.as_view(), name="schema-v1"),

    # Swagger UI
    path(
        "docs/",
        SpectacularSwaggerView.as_view(url_name="schema-v1"),
        name="swagger-v1",
    ),
]
