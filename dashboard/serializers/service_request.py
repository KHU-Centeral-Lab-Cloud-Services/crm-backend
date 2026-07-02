from rest_framework import serializers

from dashboard.models import ServiceRequest, Service, Status
from dashboard.services.cost import cost_calculator
from dashboard.services.hydrator import hydrate_schema
from dashboard.validators import validate_schema


class ServiceRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServiceRequest

        fields = (
            "service",
            "sample_count",
            "payload",
        )

    payload = serializers.JSONField()

    def create(self, validated_data):
        service = validated_data["service"]
        payload = validated_data["payload"]
        sample_count = validated_data.get("sample_count")

        device = service.current_device

        if device is None:
            raise serializers.ValidationError(
                {
                    "service":
                        "فرم فعالی برای این خدمت تعریف نشده است."
                }
            )

        errors = validate_schema(
            device.schema,
            payload,
        )

        if errors:
            raise serializers.ValidationError(
                {
                    "payload": errors,
                }
            )

        hydrated_payload = hydrate_schema(
            device.schema,
            payload,
        )

        base_cost = cost_calculator(
            service.current_price,
            sample_count,
        )

        return ServiceRequest.objects.create(
            service=service,
            requester=self.context["request"].user.customerprofile,

            payload=hydrated_payload,

            sample_count=sample_count,

            # TODO: ask about the form code algorithm.
            form_code="0000",

            base_cost=base_cost,
            status=Status.PENDING,
        )


class ServiceRequestRetrieveSerializer(serializers.ModelSerializer):
    service_name = serializers.CharField(
        source="service.name",
        read_only=True,
    )

    class Meta:
        model = ServiceRequest

        fields = (
            "id",

            "form_code",

            "status",

            "payload",

            "sample_count",

            "base_cost",

            "additional_cost",

            "discount",

            "final_cost",

            "duration_of_experiment",

            "service",

            "service_name",

            "created_at",
        )

