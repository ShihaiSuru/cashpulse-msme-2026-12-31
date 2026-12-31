# CashPulse MSME

**AI-assisted cash-flow forecasting and working-capital estimator for Indian MSMEs.**

Indian MSMEs frequently face cash-flow crises even when they are profitable on paper. Delayed receivables (estimated at ₹8.1 lakh crore nationally), long GST payment cycles, and irregular UPI/bank inflows create a timing mismatch that traditional accounting tools rarely surface early enough.

CashPulse MSME turns everyday data — invoices, expected UPI receipts, and GST/TDS outflows — into a clear 13-week cash-flow forecast so founders and CAs can act before a shortfall hits.

## The Problem

- Profit is an accrual number; cash is a timing number.
- Average overdue invoices in Indian B2B trade remain high.
- GST liabilities and TDS deductions create predictable but often poorly scheduled outflows.
- Most MSMEs lack simple tools that combine these three streams into one forward view.

## The Solution

CashPulse provides a lightweight, explainable starter that:

1. Ages outstanding invoices and estimates collection probability by age bucket.
2. Projects expected UPI/bank inflows from recurring customers.
3. Schedules known GST, TDS, and fixed obligations.
4. Produces a rolling 13-week cash position and flags weeks where the balance is projected to fall below a safety buffer.
5. Estimates additional working capital needed to cover the deepest trough.

The current implementation is a pure-Python prototype that runs on sample CSV data. It is designed to be extended with real bank feeds (Account Aggregator), GST portal exports, or an LLM layer for narrative insights.

## Quick Start

```bash
# Clone and run the demo
git clone https://github.com/ShihaiSuru/cashpulse-msme-2026-12-31.git
cd cashpulse-msme-2026-12-31
python cashpulse.py
```

No external dependencies are required. The script generates realistic sample data and prints a 13-week forecast.

### Using your own data

Place two CSV files in the same directory:

**invoices.csv**
```csv
invoice_id,customer,amount,due_date,status
INV-001,ABC Traders,125000,2026-11-15,open
INV-002,XYZ Retail,84000,2026-12-01,open
```

**outflows.csv**
```csv
description,amount,date,category
GST payment,45000,2026-12-20,gst
Rent,25000,2026-12-05,fixed
```

Then run:
```bash
python cashpulse.py --invoices invoices.csv --outflows outflows.csv
```

## Sample Output

```
=== CashPulse MSME — 13-Week Forecast ===
Opening cash: ₹4,50,000

Week  1 (2026-12-31): +1,25,000  →  ₹5,75,000   OK
Week  2 (2027-01-07):  -45,000  →  ₹5,30,000   OK
...
Week  9 (2027-02-25): -1,80,000  →  ₹  85,000   SHORTFALL

Deepest trough: Week 9 (₹85,000)
Recommended working-capital buffer: ₹2,00,000
```

## Roadmap

- [ ] Connect to Account Aggregator for live bank balances
- [ ] Import GST portal JSON / GSTR-1 / GSTR-3B exports
- [ ] Simple ML collection-probability model trained on historical invoices
- [ ] WhatsApp/Telegram alert when a shortfall is projected
- [ ] Streamlit dashboard for non-technical users

## Why this matters

Cash-flow visibility is becoming the new collateral for MSME credit. Tools that make the rhythm of cash transparent help founders negotiate better payment terms, time their own supplier payments, and approach lenders with evidence rather than hope.

Built as a practical starting point for founders and developers working on Indian MSME fintech.

## License

MIT — use, modify, and ship.
