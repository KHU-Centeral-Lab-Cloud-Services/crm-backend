from rest_framework import serializers

from dashboard.models import Service, ServicePrice, ServiceDevice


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
            "id",
            "name",
            "description",
            "image",
            "lab",
            "price",
            "schema",
        )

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

    class Meta:
        model = Service
        fields = (
            "id",
            "name",
            "description",
            "image",
            "price",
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
            "name",
            "description",
            "image",
            "price",
            "schema",
        )

    def validate(self, attrs):
        instance: Service = self.instance

        if instance is None:
            return attrs

        if (
            "name" in attrs
            and attrs["name"] != instance.name
            and instance.requests.exists()
        ):
            raise serializers.ValidationError({
                "name": (
                    "به دلیل وجود درخواست‌های ثبت‌شده، تغییر نام این خدمت مجاز نیست."
                )
            })

        return attrs

    def update(self, instance: Service, validated_data):
        price = validated_data.pop("price", None)
        schema = validated_data.pop("schema", None)

        description = validated_data.get("description")
        name = validated_data.get("name")
        image = validated_data.get("image")

        if description is not None:
            instance.description = description

        if image is not None:
            instance.image = image

        if (
            name is not None
            and name != instance.name
            and not instance.requests.exists()
        ):
            instance.name = name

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

