import pytest

from dashboard.validators import validate_schema


@pytest.fixture
def schema():
    return {
        "fields": [
            {
                "id": "email",
                "type": "email",
                "required": True,
                "validation": {
                    "min_length": 5,
                    "max_length": 100,
                    "regex": None,
                },
            },
            {
                "id": "age",
                "type": "number",
                "required": True,
                "validation": {
                    "min_value": 13,
                    "max_value": 99,
                },
            },
            {
                "id": "bio",
                "type": "textarea",
                "required": False,
                "validation": {
                    "min_length": 10,
                    "max_length": 500,
                },
            },
            {
                "id": "gender",
                "type": "radio",
                "required": True,
                "options": [
                    {"label": "Male", "value": "m"},
                    {"label": "Female", "value": "f"},
                    {"label": "Other", "value": "o"},
                ],
            },
        ]
    }


@pytest.fixture
def valid_payload():
    return {
        "email": "user@example.com",
        "age": 30,
        "bio": "This is a valid biography.",
        "gender": "m",
    }


def test_valid_payload_passes(schema, valid_payload):
    assert validate_schema(schema, valid_payload) == {}


def test_required_field_missing(schema, valid_payload):
    del valid_payload["email"]

    errors = validate_schema(schema, valid_payload)

    assert errors == {
        "email": ["This field is required."]
    }

def test_number_must_be_numeric(schema, valid_payload):
    valid_payload["age"] = "twenty"

    errors = validate_schema(schema, valid_payload)

    assert errors["age"] == ["Must be a number."]

@pytest.mark.parametrize(
    ("value", "message"),
    [
        (10, "Must be at least 13."),
        (120, "Must be at most 99."),
    ],
)
def test_number_bounds(schema, valid_payload, value, message):
    valid_payload["age"] = value

    errors = validate_schema(schema, valid_payload)

    assert errors["age"] == [message]


def test_text_min_length(schema, valid_payload):
    valid_payload["bio"] = "short"

    errors = validate_schema(schema, valid_payload)

    assert errors["bio"] == [
        "Minimum length is 10."
    ]

def test_text_max_length(schema, valid_payload):
    valid_payload["bio"] = "a" * 600

    errors = validate_schema(schema, valid_payload)

    assert errors["bio"] == [
        "Maximum length is 500."
    ]

def test_regex_validation(schema, valid_payload):
    schema["fields"][0]["validation"]["regex"] = r".+@example\.com"

    valid_payload["email"] = "user@gmail.com"

    errors = validate_schema(schema, valid_payload)

    assert errors["email"] == [
        "Invalid format."
    ]


def test_regex_validation_success(schema, valid_payload):
    schema["fields"][0]["validation"]["regex"] = r".+@example\.com"

    errors = validate_schema(schema, valid_payload)

    assert errors == {}

def test_invalid_radio_option(schema, valid_payload):
    valid_payload["gender"] = "x"

    errors = validate_schema(schema, valid_payload)

    assert errors["gender"] == [
        "Invalid option."
    ]


def test_optional_field_can_be_missing(schema, valid_payload):
    del valid_payload["bio"]

    errors = validate_schema(schema, valid_payload)

    assert errors == {}

def test_schema_can_be_list(valid_payload, schema):
    errors = validate_schema(
        schema["fields"],
        valid_payload,
    )

    assert errors == {}

