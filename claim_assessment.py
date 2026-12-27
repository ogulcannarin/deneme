from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal
import math

STATUS_APPROVED = "approved"
STATUS_REJECTED = "rejected"
STATUS_REVIEW = "review"

_ZERO = Decimal("0")


def _to_money(value: object, name: str) -> Decimal:
    if isinstance(value, bool):
        raise TypeError(name + " must be a number, not bool")
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, int):
        result = Decimal(value)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(name + " must be finite")
        result = Decimal(repr(value))
    else:
        raise TypeError(name + " must be a number")
    if not result.is_finite():
        raise ValueError(name + " must be finite")
    if result < _ZERO:
        raise ValueError(name + " must not be negative")
    return result


def _check_date(value: object, name: str) -> date:
    if isinstance(value, datetime) or not isinstance(value, date):
        raise TypeError(name + " must be a date")
    return value


def _check_text(value: object, name: str) -> str:
    if not isinstance(value, str):
        raise TypeError(name + " must be a str")
    if not value:
        raise ValueError(name + " must not be empty")
    return value


@dataclass(frozen=True)
class Assessment:
    """Outcome of assessing one claim.

    reserved is the amount counted against the policy's annual limit.
    """

    claim_id: str
    status: str
    payable: Decimal
    reserved: Decimal = _ZERO


@dataclass
class Claim:
    claim_id: str
    policy_id: str
    loss_date: date
    cause: str
    amount: Decimal
    suspicious: bool = False

    def __post_init__(self) -> None:
        self.claim_id = _check_text(self.claim_id, "claim_id")
        self.policy_id = _check_text(self.policy_id, "policy_id")
        self.loss_date = _check_date(self.loss_date, "loss_date")
        self.cause = _check_text(self.cause, "cause")
        self.amount = _to_money(self.amount, "amount")
        if not isinstance(self.suspicious, bool):
            raise TypeError("suspicious must be a bool")


@dataclass
class Policy:
    policy_id: str
    covered_causes: frozenset
    start_date: date
    end_date: date
    deductible: Decimal
    annual_limit: Decimal
    paid_this_year: Decimal = _ZERO
    decided_claims: dict = field(default_factory=dict, repr=False, compare=False)

    def __post_init__(self) -> None:
        self.policy_id = _check_text(self.policy_id, "policy_id")
        if isinstance(self.covered_causes, (str, bytes)) or not isinstance(
            self.covered_causes, Iterable
        ):
            raise TypeError("covered_causes must be a collection of cause names")
        causes = frozenset(self.covered_causes)
        for cause in causes:
            _check_text(cause, "covered cause")
        self.covered_causes = causes
        self.start_date = _check_date(self.start_date, "start_date")
        self.end_date = _check_date(self.end_date, "end_date")
        if self.start_date > self.end_date:
            raise ValueError("start_date must not be after end_date")
        self.deductible = _to_money(self.deductible, "deductible")
        self.annual_limit = _to_money(self.annual_limit, "annual_limit")
        self.paid_this_year = _to_money(self.paid_this_year, "paid_this_year")
        if not isinstance(self.decided_claims, dict):
            raise TypeError("decided_claims must be a dict")


def assess_claim(policy: Policy, claim: Claim) -> Assessment:
    """Assess one claim against a policy without mutating either object."""
    if not isinstance(policy, Policy):
        raise TypeError("policy must be a Policy")
    if not isinstance(claim, Claim):
        raise TypeError("claim must be a Claim")
    if claim.policy_id != policy.policy_id:
        raise ValueError("claim belongs to a different policy")

    if claim.cause not in policy.covered_causes:
        return Assessment(claim.claim_id, STATUS_REJECTED, _ZERO, _ZERO)
    if not (policy.start_date <= claim.loss_date <= policy.end_date):
        return Assessment(claim.claim_id, STATUS_REJECTED, _ZERO, _ZERO)

    net = claim.amount - policy.deductible
    if net < _ZERO:
        net = _ZERO
    remaining = policy.annual_limit - policy.paid_this_year
    if remaining < _ZERO:
        remaining = _ZERO
    capped = min(net, remaining)

    if claim.suspicious:
        return Assessment(claim.claim_id, STATUS_REVIEW, _ZERO, capped)
    return Assessment(claim.claim_id, STATUS_APPROVED, capped, capped)


def process_claims(policy: Policy, claims: Iterable) -> list:
    """Process a batch in input order, updating the policy's annual total.

    Repeated claim_ids return their earlier decision and add nothing.
    """
    if not isinstance(policy, Policy):
        raise TypeError("policy must be a Policy")
    batch = list(claims)
    for claim in batch:
        if not isinstance(claim, Claim):
            raise TypeError("every item must be a Claim")
        if claim.policy_id != policy.policy_id:
            raise ValueError("claim belongs to a different policy")

    results = []
    for claim in batch:
        prior = policy.decided_claims.get(claim.claim_id)
        if prior is not None:
            results.append(prior)
            continue
        assessment = assess_claim(policy, claim)
        policy.paid_this_year = policy.paid_this_year + assessment.reserved
        policy.decided_claims[claim.claim_id] = assessment
        results.append(assessment)
    return results
