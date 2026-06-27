import re

from django.core.exceptions import ValidationError
from django.core.validators import validate_email


def validate_schema(schema, payload):
    errors = {}

    # Support both:
    # schema = [...]
    # schema = {"fields": [...]}
    fields = schema if isinstance(schema, list) else schema.get("fields", [])

    for field in fields:
        key = field["id"]
        value = payload.get(key)

        if field.get("required") and value is None:
            errors[key] = ["This field is required."]
            continue

        if value is None:
            continue

        validation = field.get("validation") or {}
        field_type = field["type"]

        if field_type == "number":
            if not isinstance(value, (int, float)):
                errors.setdefault(key, []).append("Must be a number.")
                continue

            minimum = validation.get("min_value")
            maximum = validation.get("max_value")

            if minimum is not None and value < minimum:
                errors.setdefault(key, []).append(
                    f"Must be at least {minimum}."
                )

            if maximum is not None and value > maximum:
                errors.setdefault(key, []).append(
                    f"Must be at most {maximum}."
                )

        elif field_type in ("text", "textarea", "email"):
            if not isinstance(value, str):
                errors.setdefault(key, []).append("Must be a string.")
                continue

            minimum = validation.get("min_length")
            maximum = validation.get("max_length")

            if minimum is not None and len(value) < minimum:
                errors.setdefault(key, []).append(
                    f"Minimum length is {minimum}."
                )

            if maximum is not None and len(value) > maximum:
                errors.setdefault(key, []).append(
                    f"Maximum length is {maximum}."
                )

            regex = validation.get("regex")
            if regex and not re.fullmatch(regex, value):
                errors.setdefault(key, []).append("Invalid format.")

            if field_type == "email":
                try:
                    validate_email(value)
                except ValidationError:
                    errors.setdefault(key, []).append("Invalid email address.")

        elif field_type == "radio":
            allowed = {
                option["value"]
                for option in field.get("options", [])
            }

            if value not in allowed:
                errors.setdefault(key, []).append("Invalid option.")

    return errors