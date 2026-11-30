"""Exceptions for non-invertible elements and inconsistent systems."""


class NotInvertibleError(ValueError):
    """Raised when ``gcd(a,m) ≠ 1`` prevents an inverse modulo ``m``."""


class InconsistentSystemError(ValueError):
    """Raised when congruences are incompatible: ``gcd(m,n) ∤ (a-b)``."""
