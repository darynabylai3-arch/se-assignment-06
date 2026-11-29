"""Order checker: validate a stock request, decide, and format the result."""
from .validation import validate_request
from .core import decide
from .output import format_errors, format_decision


def check_order(item, requested_raw, stock_raw):
    """Full pipeline: validate -> decide -> format. Returns one output string."""
    errors, requested, stock = validate_request(item, requested_raw, stock_raw)
    if errors:
        return format_errors(errors)
    return format_decision(item.strip(), decide(requested, stock))
