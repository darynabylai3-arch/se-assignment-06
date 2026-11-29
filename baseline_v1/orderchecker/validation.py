"""Input validation (BASELINE v1 - kept unchanged as the starting version)."""

MAX_QTY = 1000


def parse_int(raw):
    """Parse a raw string into an int, or return None if it is not a number."""
    try:
        return int(raw)
    except (TypeError, ValueError):
        return None


def validate_request(item, requested_raw, stock_raw):
    """Return (errors, requested, stock). errors is an empty list when valid."""
    errors = []

    if not item:
        errors.append("Item name is required.")

    requested = parse_int(requested_raw)
    if requested is None:
        errors.append("Requested quantity must be a whole number.")
    elif requested < 1:
        errors.append("Requested quantity must be at least 1.")
    elif requested > MAX_QTY:
        errors.append(f"Requested quantity must not exceed {MAX_QTY}.")

    stock = parse_int(stock_raw)
    if stock is None:
        errors.append("Stock must be a whole number.")
    elif stock < 0:
        errors.append("Stock cannot be negative.")

    return errors, requested, stock
