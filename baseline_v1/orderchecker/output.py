"""User-facing output (BASELINE v1)."""


def format_errors(errors):
    return "ERROR: " + " ".join(errors)


def format_decision(item, decision):
    if decision.status == "APPROVED":
        return f"APPROVED: {item} x{decision.fulfilled} fulfilled, 0 unfulfilled."
    if decision.status == "PARTIAL":
        return (f"PARTIAL: {item} x{decision.fulfilled} fulfilled, "
                f"{decision.unfulfilled} unfulfilled.")
    return f"REJECTED: {item} is out of stock, {decision.unfulfilled} unfulfilled."
