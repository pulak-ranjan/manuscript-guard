#!/usr/bin/env python3
"""Check whether reported statistics agree with each other. Standard library only.

  check_results.py scan paper.txt               recompute p values, percentages, CIs
  check_results.py ci 1.42 1.10 1.83 --ratio --p 0.007
                                                compare an estimate, its CI and p
  check_results.py grim 3.47 25 [--items 1]     can this mean come from n whole numbers?

An inconsistency is a prompt to look at the analysis, not proof of an error.
Exit code: 0 nothing flagged, 1 something flagged, 2 bad input.
"""
import argparse, math, re, sys
from decimal import Decimal


def betainc(a, b, x):
    """Regularised incomplete beta function (continued fraction)."""
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    if x > (a + 1) / (a + b + 2):
        return 1 - betainc(b, a, 1 - x)
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x)) / a
    tiny, c, d = 1e-300, 1.0, 1 - (a + b) * x / (a + 1)
    d = 1 / (d or tiny); h = d
    for m in range(1, 10000):
        for num in (m * (b - m) * x / ((a + 2*m - 1) * (a + 2*m)),
                    -(a + m) * (a + b + m) * x / ((a + 2*m) * (a + 2*m + 1))):
            d = 1 / ((1 + num * d) or tiny)
            c = (1 + num / c) or tiny
            h *= c * d
        if abs(c * d - 1) < 1e-14: break
    return front * h


def gammaq(a, x):
    """Regularised upper incomplete gamma function."""
    if x <= 0: return 1.0
    lead = math.exp(a * math.log(x) - x - math.lgamma(a))
    if x < a + 1:
        term = total = 1 / a; n = a
        while abs(term) > abs(total) * 1e-15:
            n += 1; term *= x / n; total += term
        return 1 - total * lead
    tiny = 1e-300; b = x + 1 - a; c = 1 / tiny; d = 1 / b; h = d
    for i in range(1, 10000):
        an = -i * (i - a); b += 2
        d = 1 / ((an * d + b) or tiny); c = (b + an / c) or tiny
        h *= c * d
        if abs(c * d - 1) < 1e-15: break
    return h * lead


def p_value(kind, x, df1=None, df2=None):
    """Two-sided for t, r and z; upper tail for F and chi-square."""
    x = abs(x)
    if kind == "z": return math.erfc(x / math.sqrt(2))
    if kind == "t": return betainc(df1 / 2, .5, df1 / (df1 + x * x))
    if kind == "r":
        return 0.0 if x >= 1 else p_value("t", x * math.sqrt(df1 / (1 - x * x)), df1)
    if kind == "F": return betainc(df2 / 2, df1 / 2, df2 / (df2 + df1 * x))
    return gammaq(df1 / 2, x / 2)


def half(s):
    """Half a unit in the last reported decimal place."""
    return 0.5 * 10.0 ** Decimal(s).as_tuple().exponent


def show(p):
    return "<.0001" if p < 1e-4 else f"{p:.4f}"


NUM = r"-?\d*\.?\d+"
STAT = re.compile(
    rf"(?<![A-Za-z])(?:(?P<k>[tFr]|chi-?squared?|chi2|\u03c7\s*[2\u00b2]|X\u00b2)\s*\(\s*(?P<d1>\d*\.?\d+)"
    rf"(?:\s*,\s*(?:N\s*=\s*\d[\d,]*|(?P<d2>\d*\.?\d+)))?\s*\)|(?P<z>[zZ]))"
    rf"\s*=\s*(?P<x>{NUM})(?P<gap>[^;()]{{0,60}}?)\bp\s*(?P<op>[<>=])\s*(?P<p>\d*\.?\d+)", re.I)
PCT = re.compile(r"(?<![\d./,])(\d[\d,]*)\s*(?:/|of|out of)\s*(\d[\d,]*)[^().%;]{0,40}\(\s*(\d+(?:\.\d+)?)\s*%")
CI = re.compile(rf"(\d+)\s*%\s*(?:CI|confidence interval)\s*[:=,]?\s*[\[(]?\s*({NUM})\s*(?:to|,|;|-)\s*({NUM})", re.I)


def scan(text):
    text = (text.replace("\u2212", "-").replace("\u2013", "-").replace("\u00a0", " ")
                .replace("\u2009", " ").replace("*", ""))
    text = re.sub(r"\s+", " ", text)
    out = []
    for m in STAT.finditer(text):
        k = m["k"] or "z"
        kind = k if k in "tFr" else ("z" if k == "z" else "chi2")
        if k == "f": kind = "F"
        elif k in "TR": kind = k.lower()
        d1 = float(m["d1"]) if m["d1"] else None
        d2 = float(m["d2"]) if m["d2"] else None
        if (kind == "F") != (d2 is not None) or d1 == 0 or d2 == 0:
            out.append((None, m[0], "couldn't read the degrees of freedom; check by hand")); continue
        x, h = abs(float(m["x"])), half(m["x"])
        if kind == "r" and x > 1:
            out.append((False, m[0], "a correlation can't exceed 1")); continue
        hi = p_value(kind, max(x - h, 0), d1, d2)
        lo = p_value(kind, min(x + h, 1) if kind == "r" else x + h, d1, d2)
        mid, p, op = p_value(kind, x, d1, d2), float(m["p"]), m["op"]
        if p > 1:
            out.append((False, m[0], "p can't exceed 1")); continue

        def fits(f):
            if op == "<": return lo * f < p
            if op == ">": return hi * f > p
            return lo * f - half(m["p"]) - 1e-12 <= p <= hi * f + half(m["p"]) + 1e-12
        ok, note = fits(1), f"recomputed p = {show(mid)}"
        if op == "=" and p == 0:
            ok, note = False, note + "; p is never exactly 0, report it as an inequality"
        elif not ok and kind in "trz" and fits(.5):
            note += f"; matches a one-sided test ({show(mid / 2)}), which the paper should state"
        elif not ok and (p < .05) != (mid < .05):
            note += "; this crosses .05"
        out.append((ok, m[0], note))
    for m in PCT.finditer(text):
        a, n = (int(g.replace(",", "")) for g in m.group(1, 2))
        if n == 0 or a > n:
            out.append((False, m[0] + ")", "count is larger than the total")); continue
        real = 100 * a / n
        out.append((abs(real - float(m[3])) <= half(m[3]) + 1e-9, m[0] + ")", f"recomputed {real:.2f}%"))
    for m in CI.finditer(text):
        a, b = float(m[2]), float(m[3])
        if a > b:
            out.append((False, m[0], "lower limit is above the upper limit"))
    return out


def check_ci(est, lo, hi, ratio, level, p):
    if not lo <= est <= hi:
        return False, "the estimate lies outside its interval"
    if ratio and lo <= 0:
        return False, "a ratio can't have a limit at or below 0"
    f = math.log if ratio else float
    e, l, h = f(est), f(lo), f(hi)
    if h == l:
        return False, "the interval has no width"
    a, b = 0.0, 40.0                                  # critical z by bisection
    for _ in range(200):
        c = (a + b) / 2
        a, b = (c, b) if p_value("z", c) > 1 - level / 100 else (a, c)
    approx = p_value("z", e / ((h - l) / (2 * a)))
    note, ok = f"p from the interval is about {show(approx)} (normal approximation)", True
    skew = abs((h + l) / 2 - e) / (h - l)
    if skew > .1:
        note += "; the estimate is off-centre, so the scale or method may differ"
    if p is not None and not (l <= 0 <= h) == (p >= 1 - level / 100):
        ok, note = False, note + f"; the interval and p = {p} disagree on significance"
    return ok, note


def grim(mean, n, items):
    d = -Decimal(mean).as_tuple().exponent
    total = n * items
    if total >= 10 ** d:
        return None, f"not informative: needs n x items below {10 ** d} at {d} decimals"
    m, q = Decimal(mean), Decimal(1).scaleb(-d) / 2
    base = int(m * total)
    ok = any(abs(Decimal(k) / total - m) <= q for k in range(base - 1, base + 3))
    return ok, "mean is possible" if ok else f"no {total} whole numbers average to {mean}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("scan"); s.add_argument("file")
    c = sub.add_parser("ci")
    for k in ("estimate", "low", "high"): c.add_argument(k, type=float)
    c.add_argument("--ratio", action="store_true", help="odds, risk or hazard ratio (log scale)")
    c.add_argument("--level", type=float, default=95); c.add_argument("--p", type=float)
    g = sub.add_parser("grim")
    g.add_argument("mean", help="exactly as reported, keeping trailing zeros")
    g.add_argument("n", type=int); g.add_argument("--items", type=int, default=1)
    for q in (c, g): q._negative_number_matcher = re.compile(r"^-\d*\.?\d+$")
    a = ap.parse_args()
    if a.cmd == "scan":
        try:
            rows = scan(open(a.file, encoding="utf-8").read())
        except (OSError, UnicodeDecodeError) as e:
            print(f"Can't read a text file there: {e}", file=sys.stderr); return 2
        if not rows:
            print("No statistics in a form this script reads. Check them by hand."); return 0
    elif a.cmd == "ci":
        rows = [(*check_ci(a.estimate, a.low, a.high, a.ratio, a.level, a.p), )]
        rows = [(rows[0][0], f"{a.estimate} ({a.low} to {a.high})", rows[0][1])]
    else:
        if a.n < 1 or a.items < 1:
            print("n and items must be at least 1", file=sys.stderr); return 2
        ok, note = grim(a.mean, a.n, a.items)
        rows = [(ok, f"mean {a.mean}, n = {a.n}", note)]
    for ok, what, note in rows:
        print(f"{ {True: 'CONSISTENT', False: 'INCONSISTENT', None: 'NOT CHECKED'}[ok]:<13} {what}\n    {note}")
    return 1 if any(r[0] is False for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
