from rest_framework import serializers
from dashboard.models import MeasurementUnit


class MeasurementUnitField(serializers.ChoiceField):
    def __init__(self, **kwargs):
        # DB values -> Persian labels
        super().__init__(
            choices=MeasurementUnit.choices,
            **kwargs,
        )

        self.label_to_value = {
            label: value
            for value, label in MeasurementUnit.choices
        }

    def to_representation(self, value):
        if value in ("", None):
            return value

        return MeasurementUnit(value).label

    def to_internal_value(self, data):
        # Accept Persian label
        if data in self.label_to_value:
            return self.label_to_value[data]

        # Also optionally accept English enum value
        return super().to_internal_value(data)