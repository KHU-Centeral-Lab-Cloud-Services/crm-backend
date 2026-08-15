from django_filters import rest_framework as filters

from dashboard.models import Lab


class LabFilter(filters.FilterSet):
    name = filters.CharFilter(
        field_name="name",
        lookup_expr="icontains",
    )

    code = filters.CharFilter(
        field_name="code",
        lookup_expr="iexact",
    )

    expert_last_name = filters.CharFilter(
        field_name="experts__user__last_name",
        lookup_expr="icontains",
    )

    is_deleted = filters.BooleanFilter(
        field_name="is_deleted",
    )

    class Meta:
        model = Lab
        fields = []
