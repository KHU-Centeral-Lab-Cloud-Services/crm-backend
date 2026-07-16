import jdatetime
from rest_framework import serializers


class JalaliDateField(serializers.DateField):
    """
    API <-> Jalali
    DB  <-> Gregorian
    """

    def to_representation(self, value):
        if value is None:
            return None

        return jdatetime.date.fromgregorian(
            date=value
        ).strftime("%Y/%m/%d")

    def to_internal_value(self, value):
        if not value:
            return None

        try:
            jy, jm, jd = map(int, value.split("/"))
            return jdatetime.date(jy, jm, jd).togregorian()
        except Exception:
            raise serializers.ValidationError(
                "Date must be in Jalali format YYYY/MM/DD."
            )