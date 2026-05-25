from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.translation import gettext_lazy as _

from accounts.validators import validate_iranian_national_code, phone_regex


class CustomUser(AbstractUser):
    # --- Custom Fields ---

    phone_number = models.CharField(
        max_length=13,
        unique=True,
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

    # --- Authentication Configuration ---

    # Set national_code as the login identifier
    USERNAME_FIELD = 'national_code'

    # REQUIRED_FIELDS lists fields prompted when creating a superuser via createsuperuser
    REQUIRED_FIELDS = ['phone_number', 'first_name', 'last_name']

    class Meta:
        verbose_name = _("کاربر")
        verbose_name_plural = _("کاربران")