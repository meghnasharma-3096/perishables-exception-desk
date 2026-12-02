"""Synthetic daily demand. Seeded, so every run gives the same numbers. All values are assumptions for a simulated business."""
import random

# product: (average units per day, weekend uplift, noise share)
PRODUCTS = {"MILK": (300, 1.15, 0.12), "CURD": (120, 1.10, 0.15), "PANEER": (60, 1.20, 0.18),
            "TOMATO": (250, 1.05, 0.20), "SPINACH": (90, 1.08, 0.22)}
WEEKDAY_SHAPE = [0.97, 0.95, 0.96, 1.00, 1.04, 1.06, 1.02]  # Mon..Sun, mean about 1.0


def series(product, days, seed):
    base, uplift, noise = PRODUCTS[product]
    rng = random.Random(f"{seed}-{product}")
    out = []
    for d in range(days):
        trend = 1 + 0.0008 * d
        weekday = WEEKDAY_SHAPE[d % 7] * (uplift if d % 7 in (5, 6) else 1.0)
        out.append(max(0, round(base * trend * weekday * rng.gauss(1.0, noise))))
    return out
