import random

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from accounts.validators import validate_iranian_national_code


User = get_user_model()


def generate_valid_national_code():
    while True:
        first_nine = [random.randint(0, 9) for _ in range(9)]

        if len(set(first_nine)) == 1:
            continue

        weights = [10, 9, 8, 7, 6, 5, 4, 3, 2]
        s = sum(d * w for d, w in zip(first_nine, weights))
        r = s % 11

        check_digit = r if r < 2 else 11 - r
        code = "".join(map(str, first_nine)) + str(check_digit)

        try:
            validate_iranian_national_code(code)
            if not User.objects.filter(national_code=code).exists():
                return code
        except ValidationError:
            continue
