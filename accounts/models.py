from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from accounts.validators import validate_iranian_national_code, phone_regex

class CustomUserManager(BaseUserManager):
    def create_user(self, national_code, password=None, **extra_fields):
        if not national_code:
            raise ValueError(_("National code must be set."))

        # Optional: normalize email if present
        email = extra_fields.get("email")
        if email:
            extra_fields["email"] = self.normalize_email(email)

        user = self.model(national_code=national_code, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, national_code, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError(_("Superuser must have is_staff=True."))
        if extra_fields.get("is_superuser") is not True:
            raise ValueError(_("Superuser must have is_superuser=True."))

        return self.create_user(national_code, password, **extra_fields)


class CustomUser(AbstractUser):
    # --- Custom Fields ---

    phone_number = models.CharField(
        max_length=13,
        unique=True,
        null=True,
        validators=[phone_regex],
        verbose_name=_("شماره موبایل")
    )

    national_code = models.CharField(
        max_length=10,
        unique=True,
        validators=[validate_iranian_national_code],
        verbose_name=_("کد ملی"),
    )

    # --- Overriding Default Fields for Persian Labels ---

    first_name = models.CharField(_("نام"), max_length=150, blank=True)
    last_name = models.CharField(_("نام خانوادگی"), max_length=150, blank=True)
    email = models.EmailField(_("آدرس ایمیل"), blank=True)
    is_staff = models.BooleanField(
        _("وضعیت کارمندی"),
        default=False,
        help_text=_("مشخص می‌کند که آیا کاربر می‌تواند وارد پنل مدیریت شود یا خیر."),
    )
    is_active = models.BooleanField(
        _("فعال"),
        default=True,
        help_text=_("مشخص می‌کند که آیا با این کاربر برخورد فعال شود یا خیر. به جای حذف اکانت از این گزینه استفاده کنید."),
    )
    date_joined = models.DateTimeField(_("تاریخ عضویت"), auto_now_add=True)

    # Note: username is still required by Django's internal machinery unless
    # you remove it, so we set null=True and blank=True.
    username = models.CharField(
        _("نام کاربری"),
        max_length=150,
        unique=False,
        null=True,
        blank=True,
    )

    # used for Accounting API
    verified_at = models.DateTimeField(null=True, blank=True, db_column="verifiedAt")

    objects = CustomUserManager()

    # --- Authentication Configuration ---

    # Set national_code as the login identifier
    USERNAME_FIELD = 'national_code'

    # REQUIRED_FIELDS lists fields prompted when creating a superuser via createsuperuser
    REQUIRED_FIELDS = ['phone_number', 'first_name', 'last_name']

    def get_full_name(self):
        full_name = super().get_full_name()
        if full_name.strip():
            return full_name
        else:
            return f"کاربر ({self.national_code})"


    class Meta:
        verbose_name = _("کاربر")
        verbose_name_plural = _("کاربران")



class Otp(models.Model):
    id = models.AutoField(primary_key=True)
    identifier = models.CharField(max_length=255, db_column="identifier")
    code = models.IntegerField(db_column="code")
    secret = models.CharField(max_length=255, db_column="secret")
    payload = models.TextField(null=True, db_column="payload")
    created_at = models.DateTimeField(auto_now_add=True, db_column="createdAt")
    updated_at = models.DateTimeField(auto_now=True, null=True, db_column="updatedAt")
    deleted_at = models.DateTimeField(null=True, db_column="deletedAt")

    class Meta:
        db_table = 'otp'
