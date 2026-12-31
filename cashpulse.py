#!/usr/bin/env python3
"""
CashPulse MSME — 13-week cash-flow forecaster for Indian MSMEs.

A practical starter that:
- Ages open invoices and applies simple collection-probability curves
- Projects recurring UPI / bank inflows
- Schedules GST, TDS and fixed outflows
- Flags weeks where cash falls below a safety buffer
- Estimates the working-capital top-up required

No external dependencies. Run with sample data or your own CSVs.
"""

from __future__ import annotations

import argparse
import csv
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import List


# ---------------------------------------------------------------------------
# Collection probability by days overdue (simple heuristic, replace with ML later)
# ---------------------------------------------------------------------------
COLLECTION_CURVE = {
    0: 0.92,    # not yet due
    15: 0.75,
    30: 0.55,
    45: 0.35,
    60: 0.20,
    90: 0.08,
}


def collection_probability(days_overdue: int) -> float:
    """Return expected collection rate given days past due date."""
    for threshold in sorted(COLLECTION_CURVE.keys(), reverse=True):
        if days_overdue >= threshold:
            return COLLECTION_CURVE[threshold]
    return COLLECTION_CURVE[0]


@dataclass
class Invoice:
    invoice_id: str
    customer: str
    amount: float
    due_date: date
    status: str = "open"


@dataclass
class Outflow:
    description: str
    amount: float
    date: date
    category: str = "other"


def generate_sample_data(today: date) -> tuple[List[Invoice], List[Outflow]]:
    """Create realistic sample invoices and outflows for demonstration."""
    random.seed(42)
    customers = ["ABC Traders", "XYZ Retail", "Sunrise Distributors", "Metro Stores", "Apex Wholesale"]
    invoices = []
    for i in range(12):
        due = today - timedelta(days=random.randint(-10, 75))
        invoices.append(
            Invoice(
                invoice_id=f"INV-{1000+i}",
                customer=random.choice(customers),
                amount=round(random.uniform(45000, 280000), 0),
                due_date=due,
            )
        )

    outflows = [
        Outflow("GST payment (Dec)", 68500, today + timedelta(days=20), "gst"),
        Outflow("GST payment (Jan)", 72000, today + timedelta(days=50), "gst"),
        Outflow("Rent", 28000, today + timedelta(days=5), "fixed"),
        Outflow("Salary", 145000, today + timedelta(days=10), "fixed"),
        Outflow("Supplier payment", 95000, today + timedelta(days=18), "trade"),
        Outflow("TDS deposit", 18500, today + timedelta(days=7), "tds"),
    ]
    return invoices, outflows


def load_invoices(path: Path) -> List[Invoice]:
    invoices = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            invoices.append(
                Invoice(
                    invoice_id=row["invoice_id"],
                    customer=row["customer"],
                    amount=float(row["amount"]),
                    due_date=date.fromisoformat(row["due_date"]),
                    status=row.get("status", "open"),
                )
            )
    return invoices


def load_outflows(path: Path) -> List[Outflow]:
    outflows = []
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            outflows.append(
                Outflow(
                    description=row["description"],
                    amount=float(row["amount"]),
                    date=date.fromisoformat(row["date"]),
                    category=row.get("category", "other"),
                )
            )
    return outflows


def forecast(
    invoices: List[Invoice],
    outflows: List[Outflow],
    opening_cash: float,
    weeks: int = 13,
    safety_buffer: float = 100_000,
    today: date | None = None,
) -> None:
    """Print a 13-week cash-flow forecast."""
    if today is None:
        today = date.today()

    print("=== CashPulse MSME — 13-Week Forecast ===")
    print(f"As of: {today.isoformat()}")
    print(f"Opening cash: ₹{opening_cash:,.0f}\n")

    balance = opening_cash
    min_balance = opening_cash
    min_week = 0

    for week in range(1, weeks + 1):
        week_start = today + timedelta(days=(week - 1) * 7)
        week_end = week_start + timedelta(days=6)

        # Expected inflows from invoices whose expected collection falls in this week
        inflows = 0.0
        for inv in invoices:
            if inv.status.lower() != "open":
                continue
            days_overdue = (week_start - inv.due_date).days
            # Spread expected collection across the next few weeks after due date
            if 0 <= days_overdue <= 60 and (days_overdue // 7) == (week - 1):
                prob = collection_probability(days_overdue)
                inflows += inv.amount * prob * 0.4  # rough weekly realisation rate

        # Outflows scheduled in this week
        week_outflows = sum(
            o.amount for o in outflows if week_start <= o.date <= week_end
        )

        net = inflows - week_outflows
        balance += net

        flag = "SHORTFALL" if balance < safety_buffer else "OK"
        print(
            f"Week {week:2d} ({week_start.isoformat()}): "
            f"{net:+12,.0f}  →  ₹{balance:12,.0f}   {flag}"
        )

        if balance < min_balance:
            min_balance = balance
            min_week = week

    print("\n" + "=" * 50)
    print(f"Deepest trough: Week {min_week} (₹{min_balance:,.0f})")
    if min_balance < safety_buffer:
        needed = safety_buffer - min_balance
        print(f"Recommended working-capital buffer: ₹{needed:,.0f}")
    else:
        print("No shortfall projected under current assumptions.")
    print("=" * 50)


def main() -> None:
    parser = argparse.ArgumentParser(description="CashPulse MSME cash-flow forecaster")
    parser.add_argument("--invoices", type=Path, help="Path to invoices.csv")
    parser.add_argument("--outflows", type=Path, help="Path to outflows.csv")
    parser.add_argument("--opening", type=float, default=450_000, help="Opening cash balance")
    parser.add_argument("--buffer", type=float, default=100_000, help="Safety buffer")
    args = parser.parse_args()

    today = date.today()

    if args.invoices and args.outflows:
        invoices = load_invoices(args.invoices)
        outflows = load_outflows(args.outflows)
    else:
        print("No CSV files supplied — running with built-in sample data.\n")
        invoices, outflows = generate_sample_data(today)

    forecast(
        invoices,
        outflows,
        opening_cash=args.opening,
        safety_buffer=args.buffer,
        today=today,
    )


if __name__ == "__main__":
    main()
