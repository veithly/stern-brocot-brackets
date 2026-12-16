# Stern–Brocot brackets

Find the tightest rational interval **strictly containing** an exact target
when each endpoint denominator is capped. Also find the closest fraction,
recover mediant parents, or verify someone else's interval without repeating
the search. Python 3.10+, one module, no dependencies.

For example, a ratio of 355/113 must be approximated with denominator at most
20. Rounding to the nearest fraction gives 22/7, but if overshoot is forbidden
the best strict lower bound is 47/15.

```python
>>> from fractions import Fraction as F
>>> from rational_brackets import bracket, nearest, parents, verify
>>> x = F(355, 113)
>>> bracket(x, 20)
(Fraction(47, 15), Fraction(22, 7))
>>> nearest(x, 20)
Fraction(22, 7)
>>> verify(x, 20, (F(47, 15), F(22, 7)))
True
>>> verify(x, 20, (3, F(22, 7)))
False
>>> parents(F(17, 10))
(Fraction(5, 3), Fraction(12, 7))
>>> bracket(F(17, 10), 20)
(Fraction(22, 13), Fraction(29, 17))
>>> nearest(F(17, 10), 20)
Fraction(17, 10)

```

Inputs are signed built-in integers or `fractions.Fraction` and a positive
integer denominator limit. Floats and booleans are rejected. `nearest` includes
the target when representable, breaking ties toward the smaller result.
`parents` needs a noninteger: the two parent numerators and denominators add
to those of the reduced target. `verify` accepts an ordered two-tuple and
returns False for a malformed or incorrect certificate.

## Why it works

For adjacent fractions a/b < c/d with bc − ad = 1, any reduced fraction
strictly between them has denominator at least b+d: both cross-differences
are positive integers, and weighting them by d and b recovers that denominator.
The mediant attains the bound. This gives a short independent certificate;
when the target is affordable the verifier checks each side separately.

For a target p/q, a budget at least q−1 permits direct construction from one
modular inverse, with integers handled separately. For smaller budgets the
search jumps over whole runs of Stern–Brocot steps. Each jump subtracts a
multiple of one positive cross-difference from the other, as in Euclid's
algorithm, or exhausts the remaining budget. This takes O(log(q+1)) arithmetic
steps and a constant number of live integers. Bit costs depend on input size.

## Test

Run `python -m unittest -q` and `python -m doctest README.md`. The suite checks
39,886 cases against independently sorted fraction grids, plus huge limits,
long Euclidean chains, bad certificates, and exact tie handling.

MIT licensed.
