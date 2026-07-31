from django.contrib.auth import get_user_model
from rest_framework import serializers

from dashboard.models import CustomerProfile, CustomerType, ExternalCustomerType

User = get_user_model()


class LoginSerializer(serializers.Serializer):
    nationalId = serializers.CharField(required=False, allow_blank=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        national_id = attrs.get("nationalId")
        email = attrs.get("email")
        password = attrs["password"]

        if not national_id and not email:
            raise serializers.ValidationError(
                "Either nationalId or email must be provided."
            )

        if national_id:
            try:
                user = User.objects.get(national_code=national_id)
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid credentials.")

        else:
            try:
                user = User.objects.get(email=email)
            except User.DoesNotExist:
                raise serializers.ValidationError("Invalid credentials.")

        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials.")

        if not user.is_active:
            raise serializers.ValidationError("User account is disabled.")

        attrs["user"] = user
        return attrs



class UserInfoSerializer(serializers.Serializer):
    id = serializers.IntegerField(source="pk")
    nationalId = serializers.CharField(source="national_code")
    firstName = serializers.CharField(source="first_name")
    lastName = serializers.CharField(source="last_name")
    email = serializers.EmailField()

    customerType = serializers.SerializerMethodField()

    def get_customerType(self, obj):
        try:
            return obj.customerprofile.customer_type
        except CustomerProfile.DoesNotExist:
            return None


class CaseInsensitiveChoiceField(serializers.ChoiceField):
    def to_internal_value(self, data):
        if isinstance(data, str):
            data = data.upper()
        return super().to_internal_value(data)

class SignupSerializer(serializers.Serializer):
    customerType = CaseInsensitiveChoiceField(
        choices=CustomerType.choices
    )

    externalCustomerType = CaseInsensitiveChoiceField(
        choices=ExternalCustomerType.choices,
        required=False,
        allow_null=True,
    )

    email = serializers.EmailField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True)

    nationalId = serializers.CharField()

    # Student
    studentId = serializers.CharField(required=False, allow_blank=True)
    studentFirstName = serializers.CharField(required=False, allow_blank=True)
    studentLastName = serializers.CharField(required=False, allow_blank=True)

    # Professor
    professorId = serializers.CharField(required=False, allow_blank=True)
    professorFirstName = serializers.CharField(required=False, allow_blank=True)
    professorLastName = serializers.CharField(required=False, allow_blank=True)

    # External - Legal
    legalExternalId = serializers.CharField(required=False, allow_blank=True)
    legalExternalName = serializers.CharField(required=False, allow_blank=True)
    legalExternalPhoneNumber = serializers.CharField(required=False, allow_blank=True)
    legalExternalPersonName = serializers.CharField(required=False, allow_blank=True)

    # External - Real
    realExternalFirstName = serializers.CharField(required=False, allow_blank=True)
    realExternalLastName = serializers.CharField(required=False, allow_blank=True)
    realExternalPhoneNumber = serializers.CharField(required=False, allow_blank=True)
    realExternalEmail = serializers.EmailField(required=False, allow_blank=True)
    realExternalNationalId = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        customer_type = attrs["customerType"]
        external_type = attrs.get("externalCustomerType")

        self._validate_duplicates(attrs)

        if customer_type.upper() == CustomerType.STUDENT:
            self._require_fields(
                attrs,
                [
                    "studentId",
                    "studentFirstName",
                    "studentLastName",
                ],
            )

            if CustomerProfile.objects.filter(
                student_id=attrs["studentId"]
            ).exists():
                raise serializers.ValidationError(
                    {"studentId": "Student ID already exists."}
                )

        elif customer_type.upper() == CustomerType.PROFESSOR:
            self._require_fields(
                attrs,
                [
                    "professorId",
                    "professorFirstName",
                    "professorLastName",
                ],
            )

            if CustomerProfile.objects.filter(
                professor_id=attrs["professorId"]
            ).exists():
                raise serializers.ValidationError(
                    {"professorId": "Professor ID already exists."}
                )

        elif customer_type.upper() == CustomerType.EXTERNAL:

            if external_type is None:
                raise serializers.ValidationError(
                    {
                        "externalCustomerType":
                            "This field is required."
                    }
                )

            if external_type.upper() == ExternalCustomerType.REAL:

                self._require_fields(
                    attrs,
                    [
                        "realExternalFirstName",
                        "realExternalLastName",
                        "realExternalPhoneNumber",
                        "realExternalEmail",
                        "realExternalNationalId",
                    ],
                )

            elif external_type.upper() == ExternalCustomerType.LEGAL:

                self._require_fields(
                    attrs,
                    [
                        "legalExternalId",
                        "legalExternalName",
                        "legalExternalPhoneNumber",
                        "legalExternalPersonName",
                    ],
                )

            else:
                raise serializers.ValidationError(
                    {
                        "externalCustomerType":
                            "Invalid external customer type."
                    }
                )

        else:
            raise serializers.ValidationError(
                {
                    "customerType": "Invalid customer type."
                }
            )

        return attrs

    def _validate_duplicates(self, attrs):
        national_code = attrs["nationalId"]

        if User.objects.filter(national_code=national_code).exists():
            raise serializers.ValidationError(
                {
                    "nationalId": "National ID already exists."
                }
            )

        email = attrs.get("email")
        if email and User.objects.filter(email=email).exists():
            raise serializers.ValidationError(
                {
                    "email": "Email already exists."
                }
            )

    @staticmethod
    def _require_fields(attrs, fields):
        errors = {}

        for field in fields:
            value = attrs.get(field)

            if value is None:
                errors[field] = "This field is required."
            elif isinstance(value, str) and not value.strip():
                errors[field] = "This field is required."

        if errors:
            raise serializers.ValidationError(errors)