from decimal import Context, Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from typing import Any

KURUS = Decimal('0.01')
_CTX = Context(prec=60, rounding=ROUND_HALF_UP)


def _to_decimal(value: Any, name: str) -> Decimal:
    # Accept Decimal, int, float (via str), or numeric str; reject everything else.
    if isinstance(value, bool):
        raise ValueError(name + ' bool degeri olamaz')
    try:
        if isinstance(value, Decimal):
            result = value
        elif isinstance(value, float):
            result = Decimal(str(value))
        elif isinstance(value, (int, str)):
            result = Decimal(value)
        else:
            raise ValueError(name + ' desteklenmeyen tipte')
    except InvalidOperation as exc:
        raise ValueError(name + ' sayi olarak okunamadi') from exc
    if not result.is_finite():
        raise ValueError(name + ' sonlu bir sayi olmali')
    return result


def _kurus(value: Decimal) -> Decimal:
    # Round to the kurus, half up.
    return value.quantize(KURUS, rounding=ROUND_HALF_UP)


def payment_schedule(amount: Any, monthly_rate: Any, months: Any) -> list[dict[str, Any]]:
    # Equal-installment plan. monthly_rate is a fraction (0.02 means 2 percent).
    principal_total = _to_decimal(amount, 'amount')
    rate = _to_decimal(monthly_rate, 'monthly_rate')

    if isinstance(months, bool) or not isinstance(months, int):
        raise ValueError('months tam sayi olmali')
    if months < 1:
        raise ValueError('months en az 1 olmali')
    if principal_total <= 0:
        raise ValueError('amount pozitif olmali')
    if rate <= -1:
        raise ValueError('monthly_rate -1 degerinden buyuk olmali')

    with localcontext(_CTX):
        if principal_total != _kurus(principal_total):
            raise ValueError('amount kurus hassasiyetinde olmali')

        if rate == 0:
            installment_base = _kurus(principal_total / months)
        else:
            growth = (1 + rate) ** months
            denominator = 1 - 1 / growth
            installment_base = _kurus(principal_total * rate / denominator)

        rows: list[dict[str, Any]] = []
        remaining = principal_total
        for month in range(1, months + 1):
            interest = _kurus(remaining * rate)
            if month == months:
                # Last installment clears the remaining balance exactly.
                principal_part = remaining
                installment = principal_part + interest
            else:
                installment = installment_base
                principal_part = installment - interest
            remaining = remaining - principal_part
            rows.append({
                'month': month,
                'installment': installment,
                'interest': interest,
                'principal': principal_part,
                'remaining': remaining,
            })
    return rows
