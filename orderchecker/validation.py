"""Input validation (FINAL v2 - fixes F1, F2, F3 from the agentic review)."""
import re

MAX_QTY = 1000

# ASCII digits only, optional leading minus. Rejects '_' separators, '+' signs,
# and Unicode digits such as Arabic-Indic '٣' (F1, F2, F4).
_WHOLE_NUMBER = re.compile(r"-?[0-9]+")


def parse_int(raw):
    """Parse a raw string into an int, or return None if it is not a whole number."""
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if not _WHOLE_NUMBER.fullmatch(text):
        return None
    return int(text)


def validate_request(item, requested_raw, stock_raw):
    """Return (errors, requested, stock). errors is an empty list when valid."""
    errors = []

    # F3 fix: whitespace-only names are blank.
    if not isinstance(item, str) or not item.strip():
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
