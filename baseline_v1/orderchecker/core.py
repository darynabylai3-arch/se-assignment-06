"""Core business rule (BASELINE v1). No I/O, no formatting."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    status: str      # "APPROVED" | "PARTIAL" | "REJECTED"
    fulfilled: int   # units that can be shipped now
    unfulfilled: int  # requested - fulfilled


def decide(requested, stock):
    """Rules: enough stock -> APPROVED; some stock -> PARTIAL; none -> REJECTED."""
    if requested <= stock:
        return Decision("APPROVED", requested, 0)
    if stock == 0:
        return Decision("REJECTED", 0, requested)
    return Decision("PARTIAL", stock, requested - stock)
