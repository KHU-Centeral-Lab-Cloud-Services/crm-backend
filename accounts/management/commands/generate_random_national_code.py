import random

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand

from accounts.validators import validate_iranian_national_code


def generate_valid_national_code():
    while True:
        first_nine = [random.randint(0, 9) for _ in range(9)]

        if len(set(first_nine)) == 1:
            continue

        weights = [10, 9, 8, 7, 6, 5, 4, 3, 2]
        s = sum(d * w for d, w in zip(first_nine, weights))
        r = s % 11

        check_digit = r if r < 2 else 11 - r
        code = ''.join(map(str, first_nine)) + str(check_digit)

        try:
            validate_iranian_national_code(code)
            return code
        except ValidationError:
            continue


class Command(BaseCommand):
    help = "Generate valid Iranian national codes based on the current validator logic."

    def add_arguments(self, parser):
        parser.add_argument(
            "--count",
            type=int,
            default=10,
            help="Number of national codes to generate (default: 10)",
        )
        parser.add_argument(
            "--unique",
            action="store_true",
            help="Ensure generated codes are unique within this run",
        )

    def handle(self, *args, **options):
        count = options["count"]
        unique = options["unique"]

        if count <= 0:
            self.stdout.write(self.style.ERROR("Count must be greater than 0."))
            return

        generated = set() if unique else []

        while len(generated) < count:
            code = generate_valid_national_code()
            if unique:
                generated.add(code)
            else:
                generated.append(code)

        results = list(generated) if unique else generated

        for code in results:
            self.stdout.write(code)

        self.stdout.write(
            self.style.SUCCESS(f"\nGenerated {count} valid national code(s).")
        )
