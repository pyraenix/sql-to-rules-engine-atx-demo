-- Oracle PL/SQL: Discount calculation stored procedure
-- Business rules:
--   - Loyalty tier GOLD: 15% discount
--   - Loyalty tier SILVER: 10% discount
--   - Order total > $500: additional 5% discount
--   - Black Friday flag: additional 20% discount (stacks)
--   - Maximum combined discount: 40%

CREATE OR REPLACE PROCEDURE calculate_discount(
    p_customer_id   IN  NUMBER,
    p_order_total   IN  NUMBER,
    p_is_black_friday IN BOOLEAN DEFAULT FALSE,
    p_discount_pct  OUT NUMBER,
    p_final_total   OUT NUMBER
) IS
    v_loyalty_tier VARCHAR2(20);
    v_base_discount NUMBER := 0;
    v_volume_discount NUMBER := 0;
    v_promo_discount NUMBER := 0;
    v_total_discount NUMBER := 0;
BEGIN
    -- Get customer loyalty tier
    SELECT loyalty_tier INTO v_loyalty_tier
    FROM customers
    WHERE customer_id = p_customer_id;

    -- Base discount from loyalty tier
    IF v_loyalty_tier = 'GOLD' THEN
        v_base_discount := 15;
    ELSIF v_loyalty_tier = 'SILVER' THEN
        v_base_discount := 10;
    ELSIF v_loyalty_tier = 'BRONZE' THEN
        v_base_discount := 5;
    ELSE
        v_base_discount := 0;
    END IF;

    -- Volume discount
    IF p_order_total > 1000 THEN
        v_volume_discount := 10;
    ELSIF p_order_total > 500 THEN
        v_volume_discount := 5;
    ELSE
        v_volume_discount := 0;
    END IF;

    -- Promotional discount
    IF p_is_black_friday THEN
        v_promo_discount := 20;
    END IF;

    -- Combine and cap
    v_total_discount := v_base_discount + v_volume_discount + v_promo_discount;
    IF v_total_discount > 40 THEN
        v_total_discount := 40;
    END IF;

    p_discount_pct := v_total_discount;
    p_final_total := p_order_total * (1 - v_total_discount / 100);

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        p_discount_pct := 0;
        p_final_total := p_order_total;
END calculate_discount;
/
