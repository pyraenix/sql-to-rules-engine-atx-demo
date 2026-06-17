"""Discount calculation rules engine.

Consolidates business rules from Oracle PL/SQL, T-SQL, and PostgreSQL PL/pgSQL
stored procedures into a single Python module.
"""

import dataclasses
import enum


class CustomerTier(enum.Enum):
    GOLD = "GOLD"
    SILVER = "SILVER"
    BRONZE = "BRONZE"
    STANDARD = "STANDARD"


@dataclasses.dataclass
class DiscountResult:
    discount_pct: float
    final_total: float


class DiscountCalculator:
    """Calculates discounts based on customer tier, order volume, and promotions."""

    TIER_DISCOUNTS = {
        CustomerTier.GOLD: 15.0,
        CustomerTier.SILVER: 10.0,
        CustomerTier.BRONZE: 5.0,
        CustomerTier.STANDARD: 0.0,
    }

    VOLUME_THRESHOLDS = [
        (1000.0, 10.0),
        (500.0, 5.0),
    ]

    PROMO_BLACK_FRIDAY = 20.0
    MAX_DISCOUNT = 40.0

    def calculate(
        self,
        order_total: float,
        customer_tier: str,
        is_black_friday: bool = False,
    ) -> DiscountResult:
        """Calculate the total discount for an order.

        Args:
            order_total: The order total amount.
            customer_tier: Customer tier as a string (case-insensitive).
            is_black_friday: Whether the Black Friday promotion is active.

        Returns:
            DiscountResult with discount_pct and final_total.
        """
        if order_total <= 0:
            return DiscountResult(discount_pct=0.0, final_total=order_total)

        # Base discount from tier
        tier = self._resolve_tier(customer_tier)
        base_discount = self.TIER_DISCOUNTS[tier]

        # Volume discount
        volume_discount = 0.0
        for threshold, discount in self.VOLUME_THRESHOLDS:
            if order_total > threshold:
                volume_discount = discount
                break

        # Promotional discount
        promo_discount = self.PROMO_BLACK_FRIDAY if is_black_friday else 0.0

        # Combine and cap
        total_discount = base_discount + volume_discount + promo_discount
        if total_discount > self.MAX_DISCOUNT:
            total_discount = self.MAX_DISCOUNT

        final_total = order_total * (1 - total_discount / 100.0)
        return DiscountResult(discount_pct=total_discount, final_total=final_total)

    def _resolve_tier(self, customer_tier: str) -> CustomerTier:
        """Resolve a string tier name to a CustomerTier enum value."""
        if not customer_tier:
            return CustomerTier.STANDARD
        try:
            return CustomerTier(customer_tier.upper())
        except ValueError:
            return CustomerTier.STANDARD
