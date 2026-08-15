from rest_framework import serializers

from dashboard.models import Lab, LabExpertProfile
from dashboard.serializers.fields.jalali_datetime import JalaliDateTimeField


def validate_lab_code(value):
    value = value.upper()
    if len(value) != 2 or not value.isalpha():
        raise serializers.ValidationError(
            "کد خدمت باید دقیقا شامل ۲ حرف انگلیسی باشد."
        )
    return value


class LabExpertProfileSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name")

    class Meta:
        model = LabExpertProfile
        fields = ("full_name",)


class LabCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lab
        fields = (
            "code",
            "name",
            "is_deleted",
        )

    def validate_code(self, value):
        return validate_lab_code(value)

    def create(self, validated_data):
        lab = Lab.objects.create(**validated_data)
        return lab


class LabRetrieveSerializer(serializers.ModelSerializer):
    created_at = JalaliDateTimeField()
    experts = LabExpertProfileSerializer(read_only=True, many=True)

    class Meta:
        model = Lab
        fields = (
            "code",
            "name",
            "is_deleted",
            "created_at",
            "experts",
        )


class LabUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lab
        fields = (
            "code",
            "name",
            "is_deleted",
        )

    def validate_code(self, value):
        return validate_lab_code(value)

    def validate(self, attrs):
        instance: Lab = self.instance

        if instance is None:
            return attrs

        if instance.has_dependencies():
            errors = {}
            if "name" in attrs and attrs['name'] != instance.name:
                errors['name'] = "به دلیل وجود درخواست/متخصص در این آزمایشگاه، تغییر نام مجاز نیست."
            if "code" in attrs and attrs['code'] != instance.code:
                errors['code'] = "به دلیل وجود درخواست/متخصص در این آزمایشگاه، تغییر کد مجاز نیست."
            raise serializers.ValidationError(errors)
        return attrs


class LabListSerializer(serializers.ModelSerializer):
    created_at = JalaliDateTimeField()
    experts = LabExpertProfileSerializer(read_only=True, many=True)

    class Meta:
        model = Lab
        fields = (
            "code",
            "name",
            "is_deleted",
            "created_at",
            "experts"
        )
