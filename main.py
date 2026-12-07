#!/usr/bin/env python3
"""Group unpaid invoices into standard accounts-receivable aging buckets."""
import argparse
import csv
import json
import sys
from pathlib import Path

REQUIRED = ["invoice","due_date","amount","paid"]

def run(rows):
    from datetime import date
        today=date.today(); buckets={'current':0,'1-30':0,'31-60':0,'61-90':0,'90+':0}
        for r in rows:
            if r['paid'].strip().lower() in ('1','true','yes','paid'): continue
            amount=float(r['amount']); days=(today-date.fromisoformat(r['due_date'])).days
            if amount<0: raise ValueError('amount cannot be negative')
            key='current' if days<=0 else '1-30' if days<=30 else '31-60' if days<=60 else '61-90' if days<=90 else '90+'
            buckets[key]+=amount
        return {'buckets':{k:round(v,2) for k,v in buckets.items()},'outstanding':round(sum(buckets.values()),2)}

def main():
    parser = argparse.ArgumentParser(description="Group unpaid invoices into standard accounts-receivable aging buckets.")
    parser.add_argument("input", type=Path, help="Input CSV file")
    parser.add_argument("--output", type=Path, help="Write JSON report to this path")
    args = parser.parse_args()
    try:
        with args.input.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            missing = set(REQUIRED) - set(reader.fieldnames or [])
            if missing:
                raise ValueError("missing CSV columns: " + ", ".join(sorted(missing)))
            result = run(list(reader))
        rendered = json.dumps(result, indent=2, ensure_ascii=False)
        if args.output:
            args.output.write_text(rendered + "\\n", encoding="utf-8")
        else:
            print(rendered)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
