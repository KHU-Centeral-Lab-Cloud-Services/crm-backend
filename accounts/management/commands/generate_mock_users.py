from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.management.utils import generate_valid_national_code
from dashboard.models import CustomerProfile, LabExpertProfile, Lab, CustomerType
from labs_customer_service.constant import ADMIN, LAB_EXPERT, CUSTOMER

User = get_user_model()

class Command(BaseCommand):
    help = "Create demo Admin, Lab Expert and Customer users."

    PASSWORD = "123456"

    def create_user(
        self,
        *,
        first_name,
        last_name,
        phone_number,
        group,
        is_staff=False,
        is_superuser=False,
    ):
        national_code = generate_valid_national_code()

        user = User.objects.create_user(
            national_code=national_code,
            password=self.PASSWORD,
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            is_staff=is_staff,
            is_superuser=is_superuser,
            is_active=True,
        )

        user.groups.add(group)

        return user

    def handle(self, *args, **options):
        # Groups
        admin_group, _ = Group.objects.get_or_create(name=ADMIN)
        expert_group, _ = Group.objects.get_or_create(name=LAB_EXPERT)
        customer_group, _ = Group.objects.get_or_create(name=CUSTOMER)

        # Demo lab
        lab, _ = Lab.objects.get_or_create(
            code="DL",
            defaults={
                "name": "Demo Laboratory",
            },
        )

        # ---------------- Admin ----------------
        admin = User.objects.create_user(
            national_code=generate_valid_national_code(),
            password=self.PASSWORD,
            first_name="Admin",
            last_name="User",
            phone_number="+989120000001",
            is_staff=True,
            is_superuser=True,
            is_active=True,
        )
        admin.groups.add(admin_group)

        self.stdout.write(
            self.style.SUCCESS(
                f"Created Admin ({admin.national_code}) id: {admin.id}"
            )
        )

        # ---------------- Lab Expert ----------------
        expert = User.objects.filter(phone_number="+989120000002").first()

        if expert is None:
            expert = self.create_user(
                first_name="Lab",
                last_name="Expert",
                phone_number="+989120000002",
                group=expert_group,
            )

        LabExpertProfile.objects.get_or_create(
            user=expert,
            defaults={
                "lab": lab,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Lab Expert: {expert.national_code} id: {expert.id}"
            )
        )

        # ---------------- Customer ----------------
        customer = User.objects.filter(phone_number="+989120000003").first()

        if customer is None:
            customer = self.create_user(
                first_name="Demo",
                last_name="Customer",
                phone_number="+989120000003",
                group=customer_group,
            )

        CustomerProfile.objects.get_or_create(
            user=customer,
            defaults={
                "customer_type": CustomerType.STUDENT,
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Customer: {customer.national_code} id: {customer.id}"
            )
        )

        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
        self.stdout.write("")
        self.stdout.write(self.style.SUCCESS("Demo users"))
        self.stdout.write(f"Admin      : +989120000001 ({admin.national_code})")
        self.stdout.write(f"Lab Expert : +989120000002 ({expert.national_code})")
        self.stdout.write(f"Customer   : +989120000003 ({customer.national_code})")
        self.stdout.write(f"Password   : {self.PASSWORD}")
