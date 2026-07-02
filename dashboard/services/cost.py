from dashboard.models import MeasurementUnit, ServicePrice


def cost_calculator(price: ServicePrice, sample_count: int | None):
    if price is None:
        return None

    if sample_count is None:
        return None

    if (
        price.measurement_unit
        == MeasurementUnit.SAMPLE_COUNT
    ):
        return (
            price.base_price
            * sample_count
        )

    return price.base_price