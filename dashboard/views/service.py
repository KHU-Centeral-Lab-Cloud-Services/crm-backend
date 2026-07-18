from django.contrib.auth import get_user_model
from django.db.models import Count, Value, F
from django.db.models.functions import Concat
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response

from dashboard.filters.service import ServiceFilter
from dashboard.models import Service
from dashboard.permission import ServicePermission
from dashboard.serializers.service import (
    ServiceCreateSerializer, AdminServiceListSerializer, LabExpertServiceListSerializer, CustomerServiceListSerializer,
    AdminServiceRetrieveSerializer, LabExpertServiceRetrieveSerializer, CustomerServiceRetrieveSerializer,
    LabExpertServiceCreateSerializer, LabExpertServiceUpdateSerializer, ServiceUpdateSerializer,
)
from labs_customer_service.constant import ADMIN, LAB_EXPERT

User = get_user_model()

class ServiceViewSet(viewsets.ModelViewSet):
    permission_classes = [ServicePermission]
    lookup_field = "code"
    lookup_url_kwarg = "code"
    filterset_class = ServiceFilter

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    search_fields = (
        "name",
    )

    ordering_fields = (
        "name",
        "created_at",
        "request_count",
        "lab_name",
        "creator_name",
    )

    ordering = ("-created_at",)

    def get_queryset(self):
        qs = (
            Service.objects
            .select_related(
                "lab",
                "creator",
            )
            .prefetch_related(
                "prices",
                "devices",
            )
            .annotate(
                request_count=Count("requests"),
                creator_name=Concat(
                    "creator__first_name",
                    Value(" "),
                    "creator__last_name",
                ),
                lab_name=F("lab__name"),
            )
        )

        user = self.request.user

        if user.groups.filter(name=ADMIN).exists():
            return qs

        qs = qs.filter(is_deleted=False)

        if user.groups.filter(name=LAB_EXPERT).exists():
            return qs.filter(
                lab=user.labexpertprofile.lab
            )

        return qs

    def filter_queryset(self, queryset):
        queryset = super().filter_queryset(queryset)

        user = self.request.user

        if user.groups.filter(name=ADMIN).exists():
            is_deleted = self.request.query_params.get("is_deleted")

            if is_deleted is not None:
                queryset = queryset.filter(
                    is_deleted=is_deleted.lower() == "true"
                )

        return queryset

    def get_serializer_class(self):
        user = self.request.user

        is_admin = user.groups.filter(name=ADMIN).exists()
        is_lab = user.groups.filter(name=LAB_EXPERT).exists()

        if self.action == "list":
            if is_admin:
                return AdminServiceListSerializer
            if is_lab:
                return LabExpertServiceListSerializer
            return CustomerServiceListSerializer

        if self.action == "retrieve":
            if is_admin:
                return AdminServiceRetrieveSerializer
            if is_lab:
                return LabExpertServiceRetrieveSerializer
            return CustomerServiceRetrieveSerializer

        if self.action == "create":
            if is_lab:
                return LabExpertServiceCreateSerializer
            if is_admin:
                return ServiceCreateSerializer

        if self.action in ("update", "partial_update"):
            if is_lab:
                return LabExpertServiceUpdateSerializer
            if is_admin:
                return ServiceUpdateSerializer

        return AdminServiceRetrieveSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if request.user.groups.filter(name=LAB_EXPERT).exists():
            service = serializer.save(lab=request.user.labexpertprofile.lab)
        else:
            service = serializer.save()

        return Response(
            self.get_serializer(service).data,
            status=status.HTTP_201_CREATED,
        )


    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)

        instance = self.get_object()

        serializer = self.get_serializer(
            instance,
            data=request.data,
            partial=partial,
        )

        serializer.is_valid(raise_exception=True)

        service = serializer.save()

        return Response(
            self.get_serializer(service).data,
        )

    def destroy(self, request, *args, **kwargs):
        service = self.get_object()
        service.is_deleted = True
        service.save(update_fields=["is_deleted"])


        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=["get"])
    def creators(self, request, *args, **kwargs):
        if not request.user.groups.filter(name=ADMIN).exists():
            raise PermissionDenied()
        users = (
            User.objects
            .filter(
                is_active=True,
                services__isnull=False,
                groups__name__in=["admin", "lab_expert"],
            )
            .distinct()
            .order_by("first_name", "last_name")
        )

        return Response([
            {
                "id": user.id,
                "full_name": user.get_full_name(),
            }
            for user in users
        ])