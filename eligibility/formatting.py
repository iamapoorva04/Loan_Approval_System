def inr(value):
    """Format a number the Indian way: 1200000 -> ₹12,00,000"""
    try:
        n = int(round(float(value)))
    except (TypeError, ValueError):
        return value
    sign = "-" if n < 0 else ""
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return f"{sign}₹{s}"