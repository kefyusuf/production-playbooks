def allocate(prices: dict[str, int], discount: int) -> dict[str, int]:
    """Historical example: rounding each share down loses the remainder."""
    total = sum(prices.values())
    return {sku: price * discount // total for sku, price in prices.items()}
