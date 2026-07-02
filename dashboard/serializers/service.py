from rest_framework import serializers

from dashboard.models import Service, ServicePrice, ServiceDevice


def validate_service_code(value):
    value = value.upper()

    if len(value) != 3 or not value.isalpha():
        raise serializers.ValidationError(
            "کد خدمت باید دقیقا شامل ۳ حرف انگلیسی باشد."
        )

    return value

class ServicePriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ServicePrice
        fields = (
            "base_price",
            "measurement_unit",
        )


class ServiceCreateSerializer(serializers.ModelSerializer):
    price = ServicePriceSerializer(write_only=True)
    schema = serializers.JSONField(write_only=True)

    class Meta:
        model = Service
        fields = (
            "code",
            "name",
            "description",
            "image",
            "lab",
            "price",
            "schema",
        )

    def validate_code(self, value):
        return validate_service_code(value)

    def create(self, validated_data):
        price = validated_data.pop("price")
        schema = validated_data.pop("schema")

        service = Service.objects.create(**validated_data)

        ServicePrice.objects.create(
            service=service,
            **price,
        )

        ServiceDevice.objects.create(
            service=service,
            schema=schema,
            version=1,
        )

        return service


class ServiceRetrieveSerializer(serializers.ModelSerializer):
    price = serializers.SerializerMethodField()
    schema = serializers.SerializerMethodField()
    lab = serializers.CharField(
        source="lab.name",
        read_only=True
    )

    class Meta:
        model = Service
        fields = (
            "code",
            "name",
            "lab",
            "price",
            "description",
            "image",
            "schema",
        )

    def get_price(self, obj: Service):
        price = obj.current_price
        return ServicePriceSerializer(price).data if price else None

    def get_schema(self, obj: Service):
        device = obj.current_device
        return device.schema if device else None

class ServiceUpdateSerializer(serializers.ModelSerializer):
    price = ServicePriceSerializer(required=False)
    schema = serializers.JSONField(required=False)

    class Meta:
        model = Service
        fields = (
            "code",
            "name",
            "description",
            "image",
            "price",
            "schema",
        )

    def validate_code(self, value):
        return validate_service_code(value)

    def validate(self, attrs):
        instance: Service = self.instance

        if instance is None:
            return attrs
        has_requests = instance.requests.exists()
        if (
            "name" in attrs
            and attrs["name"] != instance.name
            and has_requests
        ):
            raise serializers.ValidationError({
                "name": (
                    "به دلیل وجود درخواست‌های ثبت‌شده، تغییر نام این خدمت مجاز نیست."
                )
            })

        if (
            "code" in attrs
            and attrs["code"] != instance.code
            and has_requests
        ):
            raise serializers.ValidationError({
                "code": (
                    "به دلیل وجود درخواست‌های ثبت‌شده، تغییر کد اختصاری این خدمت مجاز نیست."
                )
            })

        return attrs

    def update(self, instance: Service, validated_data):
        price = validated_data.pop("price", None)
        schema = validated_data.pop("schema", None)

        name = validated_data.get("name")
        code = validated_data.get("code")

        if "description" in validated_data:
            instance.description = validated_data["description"]

        if "image" in validated_data:
            instance.image = validated_data["image"]

        has_requests = instance.requests.exists()

        if (
            name is not None
            and name != instance.name
            and not has_requests
        ):
            instance.name = name

        if (
            code is not None
            and code != instance.code
            and not has_requests
        ):
            instance.code = code

        instance.save()

        if price is not None:
            current_price = instance.current_price

            should_create_price = (
                current_price is None
                or current_price.base_price != price["base_price"]
                or current_price.measurement_unit != price["measurement_unit"]
            )

            if should_create_price:
                ServicePrice.objects.create(
                    service=instance,
                    **price,
                )

        if schema is not None:
            current_device = instance.current_device

            should_create_schema = (
                current_device is None
                or current_device.schema != schema
            )

            if should_create_schema:
                version = (
                    1
                    if current_device is None
                    else current_device.version + 1
                )

                ServiceDevice.objects.create(
                    service=instance,
                    schema=schema,
                    version=version,
                )

        return instance



class ServiceListSerializer(serializers.ModelSerializer):
    price = serializers.SerializerMethodField()

    lab = serializers.CharField(
        source="lab.name",
        read_only=True,
    )

    url = serializers.HyperlinkedIdentityField(
        view_name="service-detail",
        lookup_field="code",
    )

    class Meta:
        model = Service

        fields = (
            "code",
            "name",
            "lab",
            "image",
            "price",
            "url",
        )

    def get_price(self, obj):
        price = obj.current_price
        return (
            ServicePriceSerializer(price).data
            if price else None
        )