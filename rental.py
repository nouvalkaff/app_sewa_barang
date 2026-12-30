"""Perhitungan biaya sewa pertama sesuai syarat dan ketentuan di faq.html."""

from calendar import monthrange
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

PREPARATION_DAYS = 7
WIB = timezone(timedelta(hours=7))
MONTHS = (
    "Januari Februari Maret April Mei Juni Juli "
    "Agustus September Oktober November Desember"
).split()


def today() -> date:
    # The hosting server may run in UTC.
    return datetime.now(WIB).date()


def tanggal(value: date) -> str:
    return f"{value.day} {MONTHS[value.month - 1]} {value.year}"


def due_in_month(value: date, due_day: int, offset: int = 0) -> date:
    """Due date `offset` months from `value`; short months use their last day."""
    year, month = divmod(value.year * 12 + value.month - 1 + offset, 12)
    month += 1
    return date(year, month, min(due_day, monthrange(year, month)[1]))


def days_in_period(start: date) -> int:
    """A month counts as 30 days, except February."""
    return monthrange(start.year, 2)[1] if start.month == 2 else 30


@dataclass(frozen=True)
class FirstRental:
    due: date  # Next rent due date.
    remaining: int  # Days left until that date.
    billed_days: int
    period_days: int
    deferred: bool  # Nothing is charged now; the first payment is on the due date.
    full_rate_from: date

    @property
    def payment_date(self) -> date:
        """Handover deadline (order date + 7 days), or the due date if deferred."""
        if self.deferred:
            return self.due
        return self.due - timedelta(days=self.billed_days)

    def cost(self, monthly: int) -> int:
        # Integer arithmetic, rounded to the nearest rupiah.
        doubled = 2 * monthly * self.billed_days + self.period_days
        return doubled // (2 * self.period_days)


def first_rental(due_day: int, start: date) -> FirstRental:
    due = due_in_month(start, due_day)
    if due < start:
        due = due_in_month(start, due_day, 1)
    remaining = (due - start).days
    if remaining > PREPARATION_DAYS:
        period_days = days_in_period(due_in_month(due, due_day, -1))
        billed = remaining - PREPARATION_DAYS
        return FirstRental(due, remaining, billed, period_days, False, due)
    period_days = days_in_period(due)
    billed = period_days - (PREPARATION_DAYS - remaining)
    return FirstRental(
        due, remaining, billed, period_days, True, due_in_month(due, due_day, 1)
    )
