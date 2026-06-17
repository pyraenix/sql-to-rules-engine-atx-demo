"""Tests for the discount calculator rules engine."""

import pytest

from src.discount_calculator import CustomerTier, DiscountCalculator, DiscountResult


@pytest.fixture
def calc():
    return DiscountCalculator()


class TestTierDiscounts:
    def test_gold_tier(self, calc):
        result = calc.calculate(100.0, "GOLD")
        assert result.discount_pct == pytest.approx(15.0)

    def test_silver_tier(self, calc):
        result = calc.calculate(100.0, "SILVER")
        assert result.discount_pct == pytest.approx(10.0)

    def test_bronze_tier(self, calc):
        result = calc.calculate(100.0, "BRONZE")
        assert result.discount_pct == pytest.approx(5.0)

    def test_unknown_tier(self, calc):
        result = calc.calculate(100.0, "PLATINUM")
        assert result.discount_pct == pytest.approx(0.0)

    def test_empty_tier(self, calc):
        result = calc.calculate(100.0, "")
        assert result.discount_pct == pytest.approx(0.0)

    def test_none_tier(self, calc):
        result = calc.calculate(100.0, None)
        assert result.discount_pct == pytest.approx(0.0)

    def test_case_insensitive_lower(self, calc):
        result = calc.calculate(100.0, "gold")
        assert result.discount_pct == pytest.approx(15.0)

    def test_case_insensitive_mixed(self, calc):
        result = calc.calculate(100.0, "Gold")
        assert result.discount_pct == pytest.approx(15.0)


class TestVolumeDiscounts:
    def test_above_1000(self, calc):
        result = calc.calculate(1500.0, "STANDARD")
        assert result.discount_pct == pytest.approx(10.0)

    def test_above_500_below_1000(self, calc):
        result = calc.calculate(750.0, "STANDARD")
        assert result.discount_pct == pytest.approx(5.0)

    def test_below_500(self, calc):
        result = calc.calculate(300.0, "STANDARD")
        assert result.discount_pct == pytest.approx(0.0)


class TestBoundaryConditions:
    def test_exactly_500(self, calc):
        result = calc.calculate(500.0, "STANDARD")
        assert result.discount_pct == pytest.approx(0.0)

    def test_exactly_1000(self, calc):
        result = calc.calculate(1000.0, "STANDARD")
        assert result.discount_pct == pytest.approx(5.0)

    def test_just_above_1000(self, calc):
        result = calc.calculate(1000.01, "STANDARD")
        assert result.discount_pct == pytest.approx(10.0)

    def test_just_above_500(self, calc):
        result = calc.calculate(500.01, "STANDARD")
        assert result.discount_pct == pytest.approx(5.0)


class TestPromotionalDiscounts:
    def test_black_friday(self, calc):
        result = calc.calculate(100.0, "STANDARD", is_black_friday=True)
        assert result.discount_pct == pytest.approx(20.0)

    def test_no_promo(self, calc):
        result = calc.calculate(100.0, "STANDARD", is_black_friday=False)
        assert result.discount_pct == pytest.approx(0.0)


class TestDiscountStacking:
    def test_gold_plus_volume(self, calc):
        result = calc.calculate(1500.0, "GOLD")
        assert result.discount_pct == pytest.approx(25.0)

    def test_silver_plus_black_friday(self, calc):
        result = calc.calculate(100.0, "SILVER", is_black_friday=True)
        assert result.discount_pct == pytest.approx(30.0)

    def test_bronze_plus_volume_plus_black_friday(self, calc):
        result = calc.calculate(1500.0, "BRONZE", is_black_friday=True)
        assert result.discount_pct == pytest.approx(35.0)


class TestDiscountCap:
    def test_gold_volume_black_friday_capped(self, calc):
        # GOLD(15) + volume>1000(10) + BF(20) = 45 -> capped at 40
        result = calc.calculate(1500.0, "GOLD", is_black_friday=True)
        assert result.discount_pct == pytest.approx(40.0)

    def test_silver_volume_black_friday_capped(self, calc):
        # SILVER(10) + volume>1000(10) + BF(20) = 40 -> exactly at cap
        result = calc.calculate(1500.0, "SILVER", is_black_friday=True)
        assert result.discount_pct == pytest.approx(40.0)


class TestEdgeCases:
    def test_zero_order_total(self, calc):
        result = calc.calculate(0.0, "GOLD")
        assert result.discount_pct == pytest.approx(0.0)
        assert result.final_total == pytest.approx(0.0)

    def test_negative_order_total(self, calc):
        result = calc.calculate(-50.0, "GOLD")
        assert result.discount_pct == pytest.approx(0.0)
        assert result.final_total == pytest.approx(-50.0)


class TestFinalTotalCalculation:
    def test_simple_discount(self, calc):
        result = calc.calculate(200.0, "GOLD")
        # 15% of 200 = 30, final = 170
        assert result.final_total == pytest.approx(170.0)

    def test_stacked_discount(self, calc):
        result = calc.calculate(1500.0, "SILVER")
        # SILVER(10) + volume(10) = 20%, final = 1500 * 0.8 = 1200
        assert result.final_total == pytest.approx(1200.0)

    def test_capped_discount(self, calc):
        result = calc.calculate(1500.0, "GOLD", is_black_friday=True)
        # Capped at 40%, final = 1500 * 0.6 = 900
        assert result.final_total == pytest.approx(900.0)

    def test_no_discount(self, calc):
        result = calc.calculate(100.0, "STANDARD")
        assert result.final_total == pytest.approx(100.0)
