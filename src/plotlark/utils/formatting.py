def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def fmt_num(v, digits=3):
    return f"{v:,.{digits}g}"
