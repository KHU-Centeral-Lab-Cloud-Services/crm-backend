from django.core.management.base import BaseCommand

from accounts.management.utils import generate_valid_national_code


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
