from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import status, viewsets
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.generics import get_object_or_404
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from dashboard.models import Lab
from dashboard.serializers.lab import (
    LabCreateSerializer,
    LabRetrieveSerializer,
    LabUpdateSerializer,
    LabListSerializer,
)


@extend_schema(tags=["Labs"])
class LabViewSet(viewsets.ModelViewSet):
    lookup_field = "code"
    lookup_url_kwarg = "code"

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    search_fields = (
        "name",
        "code"
    )

    ordering_fields = (
        "code",
    )

    filterset_fields = {
        'name': ['icontains'],
        'code': ['iexact'],
        'experts__user__last_name': ['icontains'],
    }

    serializer_classes = {
        "list": LabListSerializer,
        "create": LabCreateSerializer,
        "retrieve": LabRetrieveSerializer,
        "update": LabUpdateSerializer,
        "partial_update": LabUpdateSerializer,
    }

    def get_queryset(self):
        return Lab.objects.filter(is_deleted=False)

    # def get_permissions(self):
    #     if self.action in ["list", "retrieve"]:
    #         permission_classes = [IsAuthenticated]
    #     else:
    #         permission_classes = [IsAdminUser]
    #
    #     return [permission() for permission in permission_classes]

    def get_serializer_class(self):
        return self.serializer_classes.get(
            self.action,
            LabRetrieveSerializer
        )

    def get_object(self):
        queryset = self.filter_queryset(self.get_queryset())

        code = self.kwargs["code"].upper()

        obj = get_object_or_404(queryset, code=code)
        self.check_object_permissions(self.request, obj)
        return obj

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        lab = serializer.save()

        return Response(
            LabRetrieveSerializer(lab).data,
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
        lab = serializer.save()

        return Response(LabRetrieveSerializer(lab).data)

    def destroy(self, request, *args, **kwargs):
        lab = self.get_object()
        if lab.has_dependencies():
            raise ValidationError({
                "non_field_errors": [
                    "به دلیل وجود درخواست یا متخصص در این آزمایشگاه، حذف آن مجاز نیست."
                ]
            })
        lab.is_deleted = True
        lab.save(update_fields=["is_deleted"])
        return Response(status=status.HTTP_204_NO_CONTENT)
