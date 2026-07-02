from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.mixins import CreateModelMixin, ListModelMixin, RetrieveModelMixin
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import GenericViewSet

from dashboard.models import ServiceRequest, Status, ServiceRequestLog
from dashboard.serializers.service_request import ServiceRequestCreateSerializer, ServiceRequestRetrieveSerializer


class ServiceRequestViewSet(
    CreateModelMixin,
    ListModelMixin,
    RetrieveModelMixin,
    GenericViewSet,
):
    # permission_classes = [IsAuthenticated]
    permission_classes = []

    serializer_classes = {
        "create":
            ServiceRequestCreateSerializer,

        "retrieve":
            ServiceRequestRetrieveSerializer,

        "list":
            ServiceRequestRetrieveSerializer,
    }

    def get_queryset(self):
        qs = (
            ServiceRequest.objects
            .select_related(
                "service",
                "requester",
                "reviewer",
                "operator",
            )
        )

        # customer = self.request.user.customerprofile

        # return qs.filter(
        #     requester=customer
        # )
        return qs

    def get_serializer_class(self):
        return self.serializer_classes.get(
            self.action,
            ServiceRequestRetrieveSerializer,
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def cancel(self, request, pk=None):
        obj = self.get_object()
        from_status = obj.status
        if from_status not in (
                Status.INIT,
                Status.PENDING,
        ):
            raise ValidationError(
                {
                    "status":
                        "تنها درخواست‌های در انتظار بررسی قابل لغو هستند."
                }
            )

        to_status = Status.CANCELED
        obj.status = to_status

        obj.save(
            update_fields=["status"]
        )

        ServiceRequestLog.objects.create(from_status=from_status, to_status=to_status, logged_at=timezone.now(),
                                         creator=self.request.user, service_request=obj)
        return Response(
            ServiceRequestRetrieveSerializer(
                obj
            ).data
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        obj = serializer.save()

        ServiceRequestLog.objects.create(from_status=Status.INIT, to_status=Status.PENDING, logged_at=timezone.now(),
                                         creator=self.request.user, service_request=obj, description=None)

        return Response(
            ServiceRequestRetrieveSerializer(
                obj
            ).data,
            status=status.HTTP_201_CREATED
        )