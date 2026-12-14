def allocate(prices: dict[str, int], discount: int) -> dict[str, int]:
    """Allocate minor units proportionally; equal remainders favor earlier SKUs."""
    if not prices or any(type(price) is not int or price <= 0 for price in prices.values()):
        raise ValueError("Provide at least one SKU with a positive integer price.")
    total = sum(prices.values())
    if type(discount) is not int or not 0 <= discount <= total:
        raise ValueError("The discount must be an integer between zero and the subtotal.")

    parts = {sku: divmod(price * discount, total) for sku, price in prices.items()}
    shares = {sku: quotient for sku, (quotient, _) in parts.items()}
    remaining = discount - sum(shares.values())
    ranked = sorted(parts, key=lambda sku: (-parts[sku][1], sku))
    for sku in ranked[:remaining]:
        shares[sku] += 1
    return shares
