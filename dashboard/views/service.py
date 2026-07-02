from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import status, viewsets
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from dashboard.models import Service
from dashboard.serializers.service import (
    ServiceCreateSerializer,
    ServiceRetrieveSerializer,
    ServiceUpdateSerializer, ServiceListSerializer,
)


class ServiceViewSet(viewsets.ModelViewSet):
    # permission_classes = [IsAuthenticated]
    permission_classes = []
    lookup_field = "code"
    lookup_url_kwarg = "code"

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = (
        'lab',
    )

    search_fields = (
        "name",
        "code"
    )

    ordering_fields = (
        "name",
        "created_at",
    )

    ordering = ("-created_at",)

    serializer_classes = {
        "list": ServiceListSerializer,
        "create": ServiceCreateSerializer,
        "retrieve": ServiceRetrieveSerializer,
        "update": ServiceUpdateSerializer,
        "partial_update": ServiceUpdateSerializer,
    }

    def get_queryset(self):
        return (
            Service.objects
            .filter(is_deleted=False)
            .select_related("lab")
            .prefetch_related(
                "prices",
                "devices",
            )
        )

    def get_serializer_class(self):
        return self.serializer_classes.get(
            self.action,
            ServiceRetrieveSerializer
        )

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        service = serializer.save()

        return Response(
            ServiceRetrieveSerializer(service).data,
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
            ServiceRetrieveSerializer(service).data
        )

    def destroy(self, request, *args, **kwargs):
        service = self.get_object()
        service.is_deleted = True
        service.save(update_fields=["is_deleted"])


        return Response(status=status.HTTP_204_NO_CONTENT)