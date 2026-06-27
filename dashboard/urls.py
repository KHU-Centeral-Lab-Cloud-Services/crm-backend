from rest_framework.routers import DefaultRouter

from dashboard.views.service import ServiceViewSet

router = DefaultRouter()
router.register("services", ServiceViewSet, basename="service")

urlpatterns = router.urls