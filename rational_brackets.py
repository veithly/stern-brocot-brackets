"""Tight rational brackets with a denominator budget. Standard library only."""
from fractions import Fraction

Number = int | Fraction
Pair = tuple[Fraction, Fraction]
__all__ = ["bracket", "nearest", "parents", "verify"]


def _target(x: Number) -> Fraction:
    if type(x) not in (int, Fraction):
        raise TypeError("use an int or fractions.Fraction, not a float")
    return Fraction(x)


def _cap(limit: int) -> None:
    if type(limit) is not int:
        raise TypeError("denominator limit must be an integer")
    if limit < 1:
        raise ValueError("denominator limit must be positive")


def bracket(x: Number, limit: int) -> Pair:
    """Greatest fraction below x and least above x, denominators <= limit.

    Both bounds are strict, even when x itself fits the budget.
    """
    x = _target(x)
    _cap(limit)
    p, q = x.as_integer_ratio()
    if q == 1:
        return Fraction(p * limit - 1, limit), Fraction(p * limit + 1, limit)
    if limit >= q - 1:
        # Each neighbor has cross-difference one from x. Take the
        # largest permitted denominator in each residue class.
        inv = pow(p, -1, q)
        b = limit - (limit - inv) % q
        d = limit - (limit + inv) % q
        return Fraction((p * b - 1) // q, b), Fraction((p * d + 1) // q, d)

    a, b = p // q, 1
    c, d = a + 1, 1
    # The positive gaps are p*b-q*a and q*c-p*d. Updating a boundary
    # by t copies of its opposite preserves c*b-a*d = 1.
    left_gap, right_gap = p - q * a, q * c - p
    while b + d <= limit:
        # Equal gaps would put x at the mediant, impossible since q > limit.
        if left_gap > right_gap:
            t = min((left_gap - 1) // right_gap, (limit - b) // d)
            a, b = a + t * c, b + t * d
            left_gap -= t * right_gap
        else:
            t = min((right_gap - 1) // left_gap, (limit - d) // b)
            c, d = c + t * a, d + t * b
            right_gap -= t * left_gap
    return Fraction(a, b), Fraction(c, d)


def parents(x: Number) -> Pair:
    """Return the unique finite adjacent parents of nonintegral x."""
    x = _target(x)
    if x.denominator == 1:
        raise ValueError("an integer has no pair of finite mediant parents")
    return bracket(x, x.denominator - 1)


def nearest(x: Number, limit: int) -> Fraction:
    """Closest fraction of denominator <= limit; break ties downward."""
    x = _target(x)
    _cap(limit)
    if x.denominator <= limit:
        return x
    a, b = bracket(x, limit)
    return a if x - a <= b - x else b


def _empty(a: Fraction, b: Fraction, limit: int) -> bool:
    return (b.numerator * a.denominator - a.numerator * b.denominator == 1
            and a.denominator + b.denominator > limit)


def verify(x: Number, limit: int, pair: object) -> bool:
    """Check a pair independently using only two-by-two determinants."""
    x = _target(x)
    _cap(limit)
    if type(pair) is not tuple or len(pair) != 2:
        return False
    if any(type(y) not in (int, Fraction) for y in pair):
        return False
    a, b = map(Fraction, pair)
    if not (a < x < b and max(a.denominator, b.denominator) <= limit):
        return False
    if x.denominator <= limit:
        return _empty(a, x, limit) and _empty(x, b, limit)
    return _empty(a, b, limit)
