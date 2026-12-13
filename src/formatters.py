"""Indian Rupee (INR) and Indian numbering system formatting utilities."""

from typing import Union

Number = Union[int, float]


def format_indian_number(value: Number, decimals: int = 2) -> str:
    """Format a number using the Indian numbering system (e.g., 1,25,000.00)."""
    if value is None:
        return "0.00" if decimals > 0 else "0"

    sign = "-" if value < 0 else ""
    abs_val = abs(float(value))

    if decimals > 0:
        formatted = f"{abs_val:.{decimals}f}"
        int_part, dec_part = formatted.split(".")
    else:
        int_part = f"{round(abs_val)}"
        dec_part = ""

    if len(int_part) <= 3:
        grouped = int_part
    else:
        last_three = int_part[-3:]
        remaining = int_part[:-3]
        groups = []
        while len(remaining) > 2:
            groups.append(remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            groups.append(remaining)
        groups.reverse()
        grouped = ",".join(groups) + "," + last_three

    if decimals > 0:
        return f"{sign}{grouped}.{dec_part}"
    return f"{sign}{grouped}"


def format_inr(value: Number, decimals: int = 2) -> str:
    """Format a numeric value as Indian Rupees (e.g., ₹1,25,000.00)."""
    return f"₹{format_indian_number(value, decimals=decimals)}"


def format_qty(value: Number) -> str:
    """Format an integer quantity using Indian grouping (e.g., 1,25,000)."""
    return format_indian_number(value, decimals=0)


def format_pct(value: Number, decimals: int = 2, show_sign: bool = False) -> str:
    """Format a percentage value cleanly."""
    if value is None:
        return "0.00%"
    val = float(value)
    if show_sign:
        return f"{val:+.{decimals}f}%"
    return f"{val:.{decimals}f}%"
