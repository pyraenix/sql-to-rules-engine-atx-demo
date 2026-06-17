-- SQL Server T-SQL: Discount calculation stored procedure
-- Same business rules as PL/SQL version:
--   - Loyalty tier GOLD: 15%, SILVER: 10%, BRONZE: 5%
--   - Order total > $500: +5%, > $1000: +10%
--   - Black Friday: +20%
--   - Max combined discount: 40%

CREATE PROCEDURE dbo.CalculateDiscount
    @CustomerID INT,
    @OrderTotal DECIMAL(10, 2),
    @IsBlackFriday BIT = 0,
    @DiscountPct DECIMAL(5, 2) OUTPUT,
    @FinalTotal DECIMAL(10, 2) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @LoyaltyTier NVARCHAR(20);
    DECLARE @BaseDiscount DECIMAL(5, 2) = 0;
    DECLARE @VolumeDiscount DECIMAL(5, 2) = 0;
    DECLARE @PromoDiscount DECIMAL(5, 2) = 0;
    DECLARE @TotalDiscount DECIMAL(5, 2) = 0;

    -- Get customer loyalty tier
    SELECT @LoyaltyTier = LoyaltyTier
    FROM dbo.Customers
    WHERE CustomerID = @CustomerID;

    IF @LoyaltyTier IS NULL
    BEGIN
        SET @DiscountPct = 0;
        SET @FinalTotal = @OrderTotal;
        RETURN;
    END

    -- Base discount from loyalty tier
    SET @BaseDiscount = CASE @LoyaltyTier
        WHEN 'GOLD' THEN 15
        WHEN 'SILVER' THEN 10
        WHEN 'BRONZE' THEN 5
        ELSE 0
    END;

    -- Volume discount
    SET @VolumeDiscount = CASE
        WHEN @OrderTotal > 1000 THEN 10
        WHEN @OrderTotal > 500 THEN 5
        ELSE 0
    END;

    -- Promotional discount
    IF @IsBlackFriday = 1
        SET @PromoDiscount = 20;

    -- Combine and cap at 40%
    SET @TotalDiscount = @BaseDiscount + @VolumeDiscount + @PromoDiscount;
    IF @TotalDiscount > 40
        SET @TotalDiscount = 40;

    SET @DiscountPct = @TotalDiscount;
    SET @FinalTotal = @OrderTotal * (1 - @TotalDiscount / 100.0);
END;
GO
