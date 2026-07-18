from django_filters import rest_framework as filters

from dashboard.models import Service


class ServiceFilter(filters.FilterSet):
    lab = filters.CharFilter(field_name="lab__code")
    creator = filters.NumberFilter(field_name="creator_id")

    class Meta:
        model = Service
        fields = (
            "lab",
            "creator",
        )