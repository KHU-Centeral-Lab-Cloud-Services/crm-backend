from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework.exceptions import ValidationError

from dashboard.models import (
    CustomerProfile,
    CustomerType,
    ExternalCustomerType,
    Wallet,
)

User = get_user_model()


@transaction.atomic
def register_user(validated_data):
    customer_type = validated_data["customerType"]
    external_type = validated_data.get("externalCustomerType")

    if customer_type.upper() == CustomerType.STUDENT:
        user = _create_student(validated_data)

    elif customer_type.upper() == CustomerType.PROFESSOR:
        user = _create_professor(validated_data)

    elif customer_type.upper() == CustomerType.EXTERNAL:
        if external_type.upper() == ExternalCustomerType.REAL:
            user = _create_real_external(validated_data)
        elif external_type.upper() == ExternalCustomerType.LEGAL:
            user = _create_legal_external(validated_data)
        else:
            raise ValidationError("Invalid external customer type.")

    else:
        raise ValidationError("Invalid customer type.")

    return user


def _create_student(data):
    user = User.objects.create_user(
        national_code=data["nationalId"],
        password=data["password"],
        email=data.get("email", ""),
        first_name=data["studentFirstName"],
        last_name=data["studentLastName"],
    )

    profile = CustomerProfile.objects.create(
        user=user,
        customer_type=CustomerType.STUDENT,
        student_id=data["studentId"],
    )

    Wallet.objects.create(customer_profile=profile)

    return user


def _create_professor(data):
    user = User.objects.create_user(
        national_code=data["nationalId"],
        password=data["password"],
        email=data.get("email", ""),
        first_name=data["professorFirstName"],
        last_name=data["professorLastName"],
    )

    profile = CustomerProfile.objects.create(
        user=user,
        customer_type=CustomerType.PROFESSOR,
        professor_id=data["professorId"],
    )

    Wallet.objects.create(customer_profile=profile)

    return user


def _create_real_external(data):
    user = User.objects.create_user(
        national_code=data["realExternalNationalId"],
        password=data["password"],
        email=data["realExternalEmail"],
        first_name=data["realExternalFirstName"],
        last_name=data["realExternalLastName"],
    )

    profile = CustomerProfile.objects.create(
        user=user,
        customer_type=CustomerType.EXTERNAL,
        external_type=ExternalCustomerType.REAL,
    )

    Wallet.objects.create(customer_profile=profile)

    return user


def _create_legal_external(data):
    person_name = data["legalExternalPersonName"].strip()

    parts = person_name.split(maxsplit=1)

    first_name = parts[0]
    last_name = parts[1] if len(parts) > 1 else ""

    user = User.objects.create_user(
        national_code=data["nationalId"],
        password=data["password"],
        email=data.get("email", ""),
        first_name=first_name,
        last_name=last_name,
    )

    profile = CustomerProfile.objects.create(
        user=user,
        customer_type=CustomerType.EXTERNAL,
        external_type=ExternalCustomerType.LEGAL,
        organ_name=data["legalExternalName"],
        organ_national_id=data["legalExternalId"],
        legal_phone_number=data["legalExternalPhoneNumber"],
    )

    Wallet.objects.create(customer_profile=profile)

    return user