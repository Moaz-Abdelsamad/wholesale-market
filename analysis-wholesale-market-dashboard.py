#!/usr/bin/env python3
"""
analysis-wholesale-market-dashboard.py

Recomputes the headline numbers of the Wholesale Market Sales Dashboard report
from the raw sales file: total net sales, branch concentration, department
concentration, product group concentration and item concentration.

WHICH FILE TO POINT IT AT
-------------------------
The full dataset lives in `dashboard/sales-dashboard.xlsx` in this repository, so
the script runs with no arguments:

    python analysis-wholesale-market-dashboard.py

It reads the first worksheet, or the one you name with `--sheet`, and also takes
a CSV export of the same data:

    python analysis-wholesale-market-dashboard.py --data data/wholesale-sales.csv

If your copy of the workbook has title rows above the header, export the raw
sheet to CSV first; this script expects the header on the first row.

`data/wholesale-sample-500-rows.csv` in this repository is the first 500 lines of
the same data, so you can check that the script runs without opening the 95 MB
workbook. The figures it prints from 500 lines are not the figures in the report;
they are a sample.

WHAT THE COLUMNS ARE
--------------------
Column headers are English. Branch, department, group and item *names* are
Arabic in the source, and the script keeps them as they are. The only rename it
does is to turn headers into snake_case so the code reads clearly:

    Branch Code -> branch_code        Branch        -> branch
    Department Code -> department_code  Department   -> department
    Main Group Code -> main_group_code  Main Group   -> main_group
    Sub Group Code -> sub_group_code    Sub Group    -> sub_group
    Item Code -> item_code            Barcode       -> barcode
    Item Name -> item_name            Net Sales Qty -> net_sales_qty
    Net Sales Value -> net_sales_value

This is a snapshot file: there is no date column, so everything here is a total
over the whole file, not a trend.

Output: a printed report. No files are written.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

COLUMN_MAP = {
    "Branch Code": "branch_code",
    "Branch": "branch",
    "Department Code": "department_code",
    "Department": "department",
    "Main Group Code": "main_group_code",
    "Main Group": "main_group",
    "Sub Group Code": "sub_group_code",
    "Sub Group": "sub_group",
    "Item Code": "item_code",
    "Barcode": "barcode",
    "Item Name": "item_name",
    "Net Sales Qty": "net_sales_qty",
    "Net Sales Value": "net_sales_value",
}

REQUIRED = ["branch", "department", "main_group", "item_name", "net_sales_value"]

# Figures quoted in the report, computed on all 1,048,552 lines.
# Used only by --check, to prove the script and the report agree.
EXPECTED = {
    "total net sales (EGP)": 5_151_894_425,
    "sales lines": 1_048_552,
    "branches": 52,
    "departments": 36,
    "main groups": 210,
    "items": 70_254,
    "top 10 branches share (%)": 47.99,
    "largest branch share (%)": 7.67,
    "top 3 departments share (%)": 45.00,
    "top 10 departments share (%)": 78.94,
    "top 10 items share (%)": 8.57,
    "largest item share (%)": 1.49,
}


def load(path: Path, sheet: str | None = None) -> pd.DataFrame:
    """Read the sales file and rename the headers to snake_case."""
    if path.suffix.lower() in {".xlsx", ".xlsm", ".xls"}:
        df = pd.read_excel(path, sheet_name=sheet if sheet else 0)
    else:
        df = pd.read_csv(path, low_memory=False)

    df = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns})
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(
            "These columns are missing from %s: %s\nColumns found: %s"
            % (path.name, ", ".join(missing), ", ".join(map(str, df.columns)))
        )

    df["net_sales_value"] = pd.to_numeric(df["net_sales_value"], errors="coerce")
    df = df.dropna(subset=["net_sales_value"])
    return df


def share_table(df: pd.DataFrame, column: str, total: float) -> pd.DataFrame:
    """Sales and share of total for each value of `column`, largest first."""
    out = (
        df.groupby(column, dropna=False)["net_sales_value"]
        .agg(sales="sum", lines="size")
        .sort_values("sales", ascending=False)
        .reset_index()
    )
    out["share_pct"] = out["sales"] / total * 100
    return out


def top_share(table: pd.DataFrame, n: int) -> float:
    return table.head(n)["share_pct"].sum()


def money(value: float) -> str:
    return f"{value:,.0f}"


def report(df: pd.DataFrame, name: str) -> dict:
    total = df["net_sales_value"].sum()
    print("=" * 74)
    print("WHOLESALE SALES, %s" % name)
    print("=" * 74)
    print("Sales lines            %s" % f"{len(df):,}")
    print("Total net sales        %s EGP" % money(total))
    print()

    results = {
        "total net sales (EGP)": total,
        "sales lines": len(df),
    }

    dims = [
        ("branch", "BRANCHES", 10),
        ("department", "DEPARTMENTS", 10),
        ("main_group", "MAIN GROUPS", 10),
        ("item_name", "ITEMS", 10),
    ]
    for column, label, n in dims:
        table = share_table(df, column, total)
        count = len(table)
        print("-" * 74)
        print("%s: %s distinct" % (label, f"{count:,}"))
        print("%-44s %16s %8s" % ("", "net sales EGP", "share"))
        for _, row in table.head(n).iterrows():
            label_text = str(row[column])[:44]
            print("%-44s %16s %7.2f%%" % (label_text, money(row["sales"]), row["share_pct"]))
        print("Top %d of %d: %.2f%% of sales" % (n, count, top_share(table, n)))
        if count > n:
            print("Remaining %d: %.2f%% of sales"
                  % (count - n, 100 - top_share(table, n)))
        print()

        key = {"branch": "branches", "department": "departments",
               "main_group": "main groups", "item_name": "items"}[column]
        singular = {"branches": "branch", "departments": "department",
                    "main groups": "main group", "items": "item"}[key]
        results[key] = count
        results["top %d %s share (%%)" % (n, key)] = round(top_share(table, n), 2)
        results["largest %s share (%%)" % singular] = round(table["share_pct"].iloc[0], 2)
        if column == "branch":
            results["median branch share (%)"] = round(table["share_pct"].median(), 2)
        if column == "department":
            results["top 3 departments share (%)"] = round(top_share(table, 3), 2)

    print("=" * 74)
    print("WHAT THE REPORT CLAIMS")
    print("=" * 74)
    print("The top 10 of 52 branches make 47.99% of sales and the leader 7.67%.")
    print("The top 3 of 36 departments make 45.0% of sales, the top 10 78.94%.")
    print("The top 10 of 70,254 items make 8.57% and the best item 1.49%.")
    print("The largest main group is 9.51% of sales.")
    return results


def check(results: dict) -> int:
    """Compare the computed figures with the ones quoted in the report."""
    failures = 0
    print()
    print("=" * 74)
    print("CHECK AGAINST THE REPORT")
    print("=" * 74)
    for key, expected in EXPECTED.items():
        if key not in results:
            print("  SKIP  %-34s not computed" % key)
            continue
        actual = results[key]
        if isinstance(expected, int):
            ok = actual == expected
        else:
            ok = abs(actual - expected) <= 0.01
        print("  %s  %-34s report %-14s computed %s"
              % ("OK  " if ok else "FAIL", key,
                 f"{expected:,}" if isinstance(expected, int) else f"{expected:.2f}",
                 f"{actual:,.0f}" if key.endswith("(EGP)") or key == "sales lines"
                 else f"{actual:,.2f}" if isinstance(actual, float) else f"{actual:,}"))
        failures += 0 if ok else 1
    if failures:
        print()
        print("%d figures differ. On the 500-row sample this is expected: the "
              "sample is not the full file." % failures)
    return failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    parser.add_argument("--data", default="dashboard/sales-dashboard.xlsx",
                        help="full sales file: the workbook, or a csv export of the sheet")
    parser.add_argument("--sheet", default=None,
                        help="worksheet to read from the workbook (default: the first one)")
    parser.add_argument("--check", action="store_true",
                        help="compare the computed figures with the report's")
    args = parser.parse_args(argv)

    path = Path(args.data)
    if not path.exists():
        print("Cannot find %s." % path, file=sys.stderr)
        print("Pass the full data with --data, for example:", file=sys.stderr)
        print("  python analysis-wholesale-market-dashboard.py "
              "--data dashboard/sales-dashboard.xlsx", file=sys.stderr)
        print("The 500-row sample in this repo also works: "
              "data/wholesale-sample-500-rows.csv", file=sys.stderr)
        return 2

    df = load(path, args.sheet)
    results = report(df, path.name)
    if args.check:
        return 1 if check(results) else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
