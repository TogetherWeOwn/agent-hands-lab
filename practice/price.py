def total(prices, percent_off):
    """Sum of prices with a discount, rounded to cents."""
    return round(sum(prices) * (1 - percent_off), 2)
