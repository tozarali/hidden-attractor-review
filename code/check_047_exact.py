"""Exact equilibrium check for Llibre et al., Tables 1–2, at a=1."""

import csv
from fractions import Fraction as Q
from pathlib import Path


# First two zero equations restrict each system to a line. The last
# equation on that line is slope*t + intercept. The last column holds
# the three derivatives of the last equation at its resulting zero.
SYSTEMS = (
    ("x", "-1", "0", "-1 -.6 -2"),
    ("x", "-.5", "0", "-.5 -1 -.55"),
    ("x", "-3.4", "0", "-3.4 -1 -4"),
    ("x", "-1", "-1", "-1 -.6 -1.7"),
    ("x", "-1", "-2.7", "-1 -1.08 -1"),
    ("x", "-1", "-1", "-1 -1 -1.1"),
    ("z", "-2", "-1", "-.5 0 -2"),
    ("z", "-1", "-.1", "0 0 -1"),
    ("z", "-2", "-.3", "2 0 -2"),
    ("z", "-2", "-.1", ".95 -.3 -2"),
    ("z", "-12", "-1", "-.75 -1 -12"),
    ("z", "-66", "-1", "-35/66 0 -66"),
    ("z", "-4.9", "-1", "0 0 -4.9"),
    ("y", "-1", "-.7", "-.7 -1 -.7"),
    ("y", ".9", "1", "0 .9 -10/9"),
    ("y", "-7", "0", "0 -7 -1.4"),
    ("diagonal", "-3.1", ".57", "-3.1 0 -57/3100"),
    ("x", "-2.1", "0", "-2.1 0 -.1"),
    ("x", "-1", "-.3", "-1 .6 -.51"),
    ("x", "-11", "0", "-11 2 0"),
    ("x", "-7.1", "0", "-7.1 1 0"),
    ("x", "-6", "-.9", "-6 0 -.15"),
    ("x", "4", "-2", "4 .5 0"),
)


def coefficients(rows):
    (a, b, c), (d, e, f), (g, h, i) = rows
    return (
        -(a + e + i),
        a * e - b * d + a * i - c * g + e * i - f * h,
        -(a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)),
    )


def check(number, data):
    axis, slope, intercept, derivatives = data
    t = -Q(intercept) / Q(slope)
    if number <= 6:
        point, rows = (t, 0, 0), ((0, 1, 0), (0, 0, 1))
    elif number <= 13:
        point, rows = (0, 0, t), ((0, 1, 0), (-1, t, 0))
    elif number <= 16:
        point = (0, t, 0)
        rows = {14: ((0, 0, 1), (1, 0, 1)),
                15: ((0, 0, -1), (1, 0, -1)),
                16: ((0, 0, -1), (-1, 0, 1))}[number]
    elif number == 17:
        point, rows = (t, t, 0), ((0, 0, 1), (1, -1, 0))
    else:
        point = (t, 0, 0)
        rows = ((0, 0, -1 if number == 23 else 1),
                (0, -1, 1 if number < 20 else -1))
    a1, a2, a3 = coefficients((*rows, tuple(map(Q, derivatives.split()))))
    margin = a1 * a2 - a3
    if min(a1, a2, a3, margin) <= 0:
        raise ValueError(f"SEa{number} fails the Routh–Hurwitz test")
    return (f"SEa{number}", number in (1, 11), axis, slope, intercept,
            ", ".join(map(str, point)), a1, a2, a3, margin)


def main():
    results = [check(number, data) for number, data in enumerate(SYSTEMS, 1)]
    path = Path(__file__).resolve().parents[1] / "corpus/audit_L3/Y2_047_exact.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("system", "in_Y1", "line_parameter", "slope", "intercept",
                         "unique_equilibrium", "a1", "a2", "a3", "a1_a2_minus_a3"))
        writer.writerows(results)
    print(f"{len(results)} systems with a unique locally asymptotically stable equilibrium")


if __name__ == "__main__":
    main()
