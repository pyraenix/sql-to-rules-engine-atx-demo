-- PostgreSQL PL/pgSQL: Discount calculation function
-- Same business rules as PL/SQL and T-SQL versions:
--   - Loyalty tier GOLD: 15%, SILVER: 10%, BRONZE: 5%
--   - Order total > $500: +5%, > $1000: +10%
--   - Black Friday: +20%
--   - Max combined discount: 40%

CREATE OR REPLACE FUNCTION calculate_discount(
    p_customer_id INTEGER,
    p_order_total NUMERIC(10, 2),
    p_is_black_friday BOOLEAN DEFAULT FALSE
)
RETURNS TABLE(discount_pct NUMERIC(5, 2), final_total NUMERIC(10, 2))
LANGUAGE plpgsql
AS $$
DECLARE
    v_loyalty_tier TEXT;
    v_base_discount NUMERIC(5, 2) := 0;
    v_volume_discount NUMERIC(5, 2) := 0;
    v_promo_discount NUMERIC(5, 2) := 0;
    v_total_discount NUMERIC(5, 2) := 0;
BEGIN
    -- Get customer loyalty tier
    SELECT loyalty_tier INTO v_loyalty_tier
    FROM customers
    WHERE customer_id = p_customer_id;

    -- Customer not found
    IF NOT FOUND THEN
        discount_pct := 0;
        final_total := p_order_total;
        RETURN NEXT;
        RETURN;
    END IF;

    -- Base discount from loyalty tier
    v_base_discount := CASE v_loyalty_tier
        WHEN 'GOLD' THEN 15
        WHEN 'SILVER' THEN 10
        WHEN 'BRONZE' THEN 5
        ELSE 0
    END;

    -- Volume discount
    v_volume_discount := CASE
        WHEN p_order_total > 1000 THEN 10
        WHEN p_order_total > 500 THEN 5
        ELSE 0
    END;

    -- Promotional discount
    IF p_is_black_friday THEN
        v_promo_discount := 20;
    END IF;

    -- Combine and cap at 40%
    v_total_discount := v_base_discount + v_volume_discount + v_promo_discount;
    IF v_total_discount > 40 THEN
        v_total_discount := 40;
    END IF;

    discount_pct := v_total_discount;
    final_total := p_order_total * (1 - v_total_discount / 100.0);
    RETURN NEXT;
END;
$$;
