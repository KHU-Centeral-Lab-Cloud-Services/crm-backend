from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils.translation import gettext_lazy as _

def validate_iranian_national_code(value: str):
    """
    Validates Iranian national code (کد ملی).
    Rules (common practice, based on widely used implementations):
      - Length 8–10 digits (after stripping spaces)
      - All characters must be digits
      - Not all digits identical (e.g. 0000000000, 1111111111, ...)
      - Left-pad with zeros to 10 digits
      - Mod-11 check digit on first 9 digits:
          * weights: 10, 9, 8, 7, 6, 5, 4, 3, 2
          * s = sum(digit_i * weight_i)
          * r = s % 11
          * if r < 2: check_digit == r
            else:     check_digit == 11 - r
    """
    if not value:
        raise ValidationError(_("وارد کردن کد ملی الزامی است."))

    code = value.strip()

    if not code.isdigit():
        raise ValidationError(_("کد ملی فقط باید شامل اعداد باشد."))

    if len(code) < 8 or len(code) > 10:
        raise ValidationError(_("کد ملی باید بین ۸ تا ۱۰ رقم باشد."))

    # Left-pad to 10 digits
    code = code.zfill(10)

    # Reject codes where all digits are the same
    if len(set(code)) == 1:
        raise ValidationError(_("کد ملی وارد شده معتبر نیست."))

    digits = list(map(int, code))
    check_digit = digits[-1]
    weights = [10, 9, 8, 7, 6, 5, 4, 3, 2]

    s = sum(d * w for d, w in zip(digits[:9], weights))
    r = s % 11

    if (2 > r != check_digit) or (r >= 2 and check_digit != 11 - r):
        raise ValidationError(_("کد ملی وارد شده معتبر نیست."))


phone_regex = RegexValidator(
    regex=r'^\+989\d{9}$',
    message=_("شماره موبایل باید با فرمت '+989123456789' وارد شود (۱۳ کاراکتر).")
)