import jdatetime
from rest_framework import serializers

class JalaliDateTimeField(serializers.DateTimeField):
    def to_representation(self, value):
        if value is None:
            return None

        return jdatetime.datetime.fromgregorian(
            datetime=value
        ).strftime("%Y/%m/%d %H:%M")

    def to_internal_value(self, value):
        try:
            date_part, time_part = value.split(" ")
            jy, jm, jd = map(int, date_part.split("/"))
            hh, mm = map(int, time_part.split(":"))

            return jdatetime.datetime(
                jy, jm, jd, hh, mm
            ).togregorian()
        except Exception:
            raise serializers.ValidationError(
                "Datetime must be in Jalali format YYYY/MM/DD HH:MM."
            )