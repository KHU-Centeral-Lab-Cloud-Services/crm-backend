from django.core.validators import RegexValidator
from django.db import models
from django.utils.translation import gettext_lazy as _

from labs_customer_service.settings import AUTH_USER_MODEL

# --- Enums ---

class Status(models.TextChoices):
    INIT = "INIT", _("ایجاد شده")
    PENDING = "PENDING", _("در انتظار بررسی")
    APPROVED = "APPROVED", _("تایید شده")
    IN_PROGRESS = "IN_PROGRESS", _("در حال انجام")
    WAIT_FOR_PAY = "WAIT_FOR_PAY", _("در انتظار پرداخت")
    CANCELED = "CANCELED", _("لغو شده")
    REJECTED = "REJECTED", _("رد شده")
    COMPLETED = "COMPLETED", _("تکمیل شده")

class MeasurementUnit(models.TextChoices):
    SAMPLE_COUNT = 'SAMPLE_COUNT', _('تعداد نمونه')
    DURATION_MINUTE = 'DURATION_MINUTE', _('مدت زمان (دقیقه)')
    DURATION_HOUR = 'DURATION_HOUR', _('مدت زمان (ساعت)')
    DURATION_DAY = 'DURATION_DAY', _('مدت زمان (روز)')

class CustomerType(models.TextChoices):
    STUDENT = "STUDENT", _("دانشجو")
    PROFESSOR = "PROFESSOR", _("استاد")
    EXTERNAL = "EXTERNAL", _("خارج از دانشگاه")

class ExternalCustomerType(models.TextChoices):
    REAL = "REAL", _("حقیقی")
    LEGAL = "LEGAL", _("حقوقی")

class TransactionType(models.TextChoices):
    PAYMENT = "PAYMENT", _("پرداخت سفارش")
    TOPUP = "TOPUP", _("شارژ کیف پول")
    REFUND = "REFUND", _("بازپرداخت")

# --- Mixins ---

class DescriptionMixin(models.Model):
    description = models.TextField(null=True, blank=True, verbose_name=_("توضیحات"))

    class Meta:
        abstract = True


class TimestampMixin(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ایجاد"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("آخرین بروزرسانی"))

    class Meta:
        abstract = True


# --- Models ---


class Lab(models.Model):
    name = models.CharField(max_length=255, verbose_name=_("نام آزمایشگاه"))
    code = models.CharField(max_length=2, unique=True, null=True, validators=[
        RegexValidator(
            regex=r"^[A-Za-z]{2}$",
            message="کد آزمایشگاه باید دقیقا شامل ۲ حرف بزرگ انگلیسی باشد.",
        )
    ], verbose_name=_("کد اختصاری آزمایشگاه"))
    is_deleted = models.BooleanField(default=False, verbose_name=_("حذف شده"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("ایجاد شده"))


    def __str__(self):
        return self.name

    def has_dependencies(self):
        return self.services.exists() or self.experts.exists()


    class Meta:
        verbose_name = _("آزمایشگاه")
        verbose_name_plural = _("آزمایشگاه‌ها")


class Service(DescriptionMixin):
    name = models.CharField(max_length=255, verbose_name=_("نام خدمت"))
    code = models.CharField(max_length=3, unique=True, validators=[
        RegexValidator(
            regex=r"^[A-Za-z]{3}$",
            message="کد خدمت باید دقیقا شامل ۳ حرف بزرگ انگلیسی باشد.",
        )
    ], verbose_name=_("کد اختصاری خدمت"))
    is_deleted = models.BooleanField(default=False, verbose_name=_("حذف شده"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("تاریخ ویرایش"))
    image = models.ImageField(
        upload_to="services/",
        null=True,
        blank=True,
        verbose_name=_("تصویر خدمت"),
    )
    lab = models.ForeignKey(Lab, related_name="services", on_delete=models.CASCADE, verbose_name=_("آزمایشگاه"))
    creator = models.ForeignKey(AUTH_USER_MODEL, related_name="services", on_delete=models.CASCADE, verbose_name=_("ایجادکننده"))

    @property
    def current_price(self):
        return self.prices.order_by("-id").first()

    @property
    def current_device(self):
        return self.devices.order_by("-version").first()

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = _("خدمت")
        verbose_name_plural = _("خدمات")

class ServicePrice(models.Model):
    base_price = models.DecimalField(max_digits=15, decimal_places=0, verbose_name=_("قیمت پایه"))
    measurement_unit = models.CharField(
        max_length=20,
        choices=MeasurementUnit,
        verbose_name=_("واحد اندازه‌گیری")
    )
    service = models.ForeignKey(Service, related_name="prices", on_delete=models.CASCADE, verbose_name=_("خدمت"))

    class Meta:
        verbose_name = _("تعرفه خدمت")
        verbose_name_plural = _("تعرفه‌های خدمات")



class ServiceDevice(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت"))
    service = models.ForeignKey(Service, related_name="devices", on_delete=models.CASCADE, verbose_name=_("خدمت"))
    schema = models.JSONField(null=False)
    version = models.PositiveSmallIntegerField(default=1)

    class Meta:
        verbose_name = _("دستگاه خدمت")
        verbose_name_plural = _("دستگاه‌های خدمات")


class CustomerProfile(models.Model):
    customer_type = models.CharField(max_length=20, choices=CustomerType, verbose_name=_("نوع مشتری"))
    external_type = models.CharField(
        max_length=20, choices=ExternalCustomerType, null=True, blank=True, verbose_name=_("نوع شخصیت (حقیقی/حقوقی)")
    )
    uni_name = models.CharField(max_length=255, null=True, blank=True, verbose_name=_("نام دانشگاه"))
    organ_name = models.CharField(max_length=255, null=True, blank=True, verbose_name=_("نام سازمان"))
    organ_national_id = models.CharField(max_length=11, null=True, blank=True, verbose_name=_("شناسه ملی"))
    student_id = models.CharField(max_length=10, null=True, blank=True, unique=True, verbose_name=_("شماره دانشجویی"))
    user = models.OneToOneField(AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_("کاربر"))
    professor_id = models.CharField(max_length=6, null=True, blank=True, verbose_name=_("شماره هیات علمی"))
    legal_phone_number = models.CharField(max_length=13, null=True, blank=True, verbose_name=_("تلفن شرکت"))
    class Meta:
        verbose_name = _("پروفایل مشتری")
        verbose_name_plural = _("پروفایل‌های مشتریان")


class LabExpertProfile(models.Model):
    user = models.OneToOneField(AUTH_USER_MODEL, on_delete=models.CASCADE, verbose_name=_("کاربر"))
    lab = models.ForeignKey(Lab, related_name="experts", on_delete=models.CASCADE, verbose_name=_("آزمایشگاه"))

    class Meta:
        verbose_name = _("پروفایل کارشناس")
        verbose_name_plural = _("پروفایل‌های کارشناسان")


class ServiceRequest(models.Model):
    form_code = models.CharField(max_length=20, verbose_name=_("کد فرم"))
    payload = models.JSONField(verbose_name=_("داده‌های فرم"))
    status = models.CharField(
        max_length=24, choices=Status, default=Status.INIT, verbose_name=_("وضعیت")
    )
    duration_of_experiment = models.DecimalField(max_digits=4, decimal_places=2, null=True, verbose_name=_("مدت آزمایش"))
    sample_count = models.IntegerField(null=True, blank=True, verbose_name=_("تعداد نمونه"))
    discount = models.DecimalField(max_digits=15, decimal_places=0, null=True, verbose_name=_("مبلغ تخفیف"))
    base_cost = models.DecimalField(max_digits=15, decimal_places=0, null=True, verbose_name=_("هزینه پایه"))
    additional_cost = models.DecimalField(max_digits=15, decimal_places=0, null=True, verbose_name=_("هزینه مازاد"))
    final_cost = models.DecimalField(max_digits=15, decimal_places=0, null=True, verbose_name=_("مبلغ کل"))
    service = models.ForeignKey(Service, related_name="requests", on_delete=models.CASCADE, verbose_name=_("خدمت"))
    requester = models.ForeignKey(CustomerProfile, related_name="requests", on_delete=models.CASCADE, verbose_name=_("درخواست دهنده"))
    reviewer = models.ForeignKey(LabExpertProfile, related_name="reviewed_requests", on_delete=models.CASCADE, null=True, blank=True, verbose_name=_("بررسی کننده"))
    operator = models.ForeignKey(LabExpertProfile, related_name="operated_requests", on_delete=models.CASCADE, null=True, blank=True, verbose_name=_("کارشناس آزمایش"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ ثبت درخواست"))

    class Meta:
        verbose_name = _("درخواست خدمت")
        verbose_name_plural = _("درخواست‌های خدمات")



class ServiceRequestAttachment(DescriptionMixin):
    file = models.FileField(upload_to="lab_requests/%Y/%m/%d/", null=True, blank=True, verbose_name=_("فایل پیوست"))
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ آپلود"))
    service_request = models.ForeignKey(
        ServiceRequest, related_name='attachments', on_delete=models.CASCADE, verbose_name=_("درخواست مربوطه")
    )

    class Meta:
        verbose_name = _("نتیجه آزمایش")
        verbose_name_plural = _("نتایج آزمایش")


class ServiceRequestLog(DescriptionMixin):
    from_status = models.CharField(max_length=24, choices=Status, default=Status.INIT, verbose_name=_("از وضعیت"))
    to_status = models.CharField(max_length=24, choices=Status, default=Status.INIT, verbose_name=_("به وضعیت"))
    logged_at = models.DateTimeField(auto_now_add=True, verbose_name=_("زمان ثبت رخداد"))
    creator = models.ForeignKey(AUTH_USER_MODEL, related_name="request_logs", on_delete=models.CASCADE, verbose_name=_("ثبت کننده"))
    service_request = models.ForeignKey(ServiceRequest, related_name="logs", on_delete=models.CASCADE, verbose_name=_("درخواست مربوطه"))


    class Meta:
        verbose_name = _("تاریخچه وضعیت")
        verbose_name_plural = _("تاریخچه وضعیت‌ها")

class Order(TimestampMixin):
    total_amount = models.DecimalField(max_digits=15, decimal_places=0, verbose_name=_("مبلغ قابل پرداخت"))
    paid_amount = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name=_("مبلغ پرداخت شده"))
    is_paid = models.BooleanField(default=False, verbose_name=_("وضعیت پرداخت"))
    service_request = models.OneToOneField(ServiceRequest, on_delete=models.CASCADE, verbose_name=_("درخواست مربوطه"))

    class Meta:
        verbose_name = _("سفارش")
        verbose_name_plural = _("سفارش‌ها")


class Wallet(TimestampMixin):
    balance = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name=_("موجودی"))
    customer_profile = models.OneToOneField(CustomerProfile, on_delete=models.CASCADE, verbose_name=_("مشتری"))

    class Meta:
        verbose_name = _("کیف پول")
        verbose_name_plural = _("کیف‌های پول")


class WalletTransaction(models.Model):
    amount = models.DecimalField(max_digits=15, decimal_places=0, verbose_name=_("مبلغ تراکنش"))
    transaction_type = models.CharField(
        max_length=20, choices=TransactionType, default=TransactionType.PAYMENT, verbose_name=_("نوع تراکنش")
    )
    payment_tracking_code = models.CharField(max_length=10, null=True, blank=True, verbose_name=_("کد رهگیری"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("تاریخ تراکنش"))
    order = models.ForeignKey(Order, related_name="transactions", on_delete=models.CASCADE, null=True, blank=True, verbose_name=_("سفارش مرتبط"))
    wallet = models.ForeignKey(Wallet, related_name="transactions", on_delete=models.CASCADE, verbose_name=_("کیف پول"))

    class Meta:
        verbose_name = _("تراکنش مالی")
        verbose_name_plural = _("تراکنش‌های مالی")


class Payment(models.Model):
    id = models.AutoField(primary_key=True)
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, db_column="userId")
    status = models.CharField(max_length=255, db_column="status")
    created_at = models.DateTimeField(auto_now_add=True, db_column="createdAt")
    updated_at = models.DateTimeField(auto_now=True, null=True, db_column="updatedAt")
    deleted_at = models.DateTimeField(null=True, db_column="deletedAt")
    item_type = models.CharField(max_length=255, db_column="itemType")
    payment_code = models.CharField(max_length=10, null=True, db_column="paymentCode")
    item_id = models.IntegerField(db_column="itemId")

    class Meta:
        db_table = "payment"

class Vm(models.Model):
    id = models.AutoField(primary_key=True)
    title = models.CharField(max_length=30, db_column="title")
    ram = models.IntegerField(db_column="ram")
    cpu_code = models.IntegerField(db_column="cpuCode")
    storage = models.IntegerField(db_column="storage")
    duration = models.IntegerField(db_column="duration")
    price = models.IntegerField(db_column="price")
    created_at = models.DateTimeField(auto_now_add=True, db_column="createdAt")
    updated_at = models.DateTimeField(auto_now=True, null=True, db_column="updatedAt")
    deleted_at = models.DateTimeField(null=True, db_column="deletedAt")
    graphic = models.BooleanField(db_column="graphic")

    class Meta:
        db_table = "vm"

class VmRequest(models.Model):
    id = models.AutoField(primary_key=True)
    vm = models.ForeignKey(Vm, on_delete=models.CASCADE, db_column="vmId")
    user = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, db_column="userId")
    paid_at = models.DateTimeField(null=True, db_column="paidAt")
    created_at = models.DateTimeField(auto_now_add=True, db_column="createdAt")
    updated_at = models.DateTimeField(auto_now=True, null=True, db_column="updatedAt")
    deleted_at = models.DateTimeField(null=True, db_column="deletedAt")
    payment_id = models.IntegerField(db_column="paymentId")
    status = models.CharField(max_length=255, db_column="status")

    class Meta:
        db_table = "vm_request"


class Message(models.Model):
    id = models.AutoField(primary_key=True)
    user_id = models.ForeignKey(AUTH_USER_MODEL, on_delete=models.CASCADE, db_column="userId")
    purchase_id = models.IntegerField(null=True, db_column="purchaseId")
    title = models.CharField(max_length=100, db_column="title")
    text = models.TextField(db_column="text")
    read_at = models.DateTimeField(null=True, db_column="readAt")
    created_at = models.DateTimeField(auto_now_add=True, db_column="createdAt")
    updated_at = models.DateTimeField(auto_now=True, null=True, db_column="updatedAt")
    deleted_at = models.DateTimeField(null=True, db_column="deletedAt")


    class Meta:
        db_table = "message"
