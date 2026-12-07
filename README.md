# Wholesale Market Sales Dashboard

An Excel dashboard for a 52-branch wholesale grocery business, built on 1,048,552 sales lines. It answers one question: where does the revenue actually come from, by branch, department, product group and item.

![Dashboard](assets/dashboard.png)

## What it does

- Five charts on one page: top 10 items by sales, the best-selling item inside each department, net sales by main group, top 5 items, and sales for the Alexandria branches.
- Six pivot tables and five slicers. Any filter recalculates the whole page.
- Nothing on the page is typed in by hand: every figure is a pivot over the raw sales sheet.

## Data

`data/wholesale-sample-500-rows.csv` is the first 500 lines of the source, so the schema is readable without opening the full workbook. The complete dataset is a public Kaggle dataset of wholesale market sales.

| Column | Meaning |
| --- | --- |
| Branch Code / Branch | Store that made the sale (52 branches) |
| Department Code / Department | Top-level product department (36) |
| Main Group Code / Main Group | Product group inside the department (210) |
| Sub Group Code / Sub Group | Finer product grouping |
| Item Code / Barcode / Item Name | The product itself (70,254 distinct items) |
| Net Sales Qty | Net quantity sold, as reported by the source system |
| Net Sales Value | Net sales value in EGP |

## Results

Computed from all 1,048,552 lines: total net sales of **5,151,894,425 EGP**.

**1. Sales are spread across branches.** The top 10 of 52 branches make 47.99% of sales and the leader is only 7.67%. No single branch carries the business, so performance has to be read branch by branch.

| Rank | Branch | Sales (EGP) | Share |
| --- | --- | --- | --- |
| 1 | El Montazah | 395,250,523 | 7.67% |
| 2 | Cairo Obour | 274,331,179 | 5.32% |
| 3 | 6th of October | 265,968,926 | 5.16% |
| 4 | Mansoura | 257,069,852 | 4.99% |
| 5 | El Tagamoa | 245,110,650 | 4.76% |

**2. Departments are concentrated.** The top 3 of 36 departments make 45.0% of sales: canned goods 23.05%, herbs and spices 11.01%, groceries 10.99%. The top 10 departments make 78.94%.

**3. Item-level sales are extremely fragmented.** Across 70,254 items the top 10 together make only 8.57%, and the single best item (a 25 kg carton of New Zealand natural butter) is 1.49%. Assortment decisions, not hero products, drive this business.

**4. The largest main group** is weighed groceries at 9.51%, then imported meat at 5.22% and Shambari beef at 4.75%.

**What it means:** stock and report by department and group, and watch the top 10 branches because they are half the business. Item-level differences are too small to act on one by one.

## How it was built

- Six pivot tables over the raw sheet, five slicers connected to all of them, and ten chart objects (five visuals, each repeated on the page).
- The dashboard sheet holds only the visuals, so the file stays readable: data on one sheet, decisions on the other.
- The source has no date column, so this is a snapshot of sales, not a time series.

## What I'd do next

- Add a date dimension so the dashboard can show trend, not only totals.
- Move the model into Power Pivot or Power BI to cut the file size and keep the slicers fast at a million rows.

## Files

- `dashboard/sales-dashboard.xlsx`: the workbook with the dashboard page.
- `data/wholesale-sample-500-rows.csv`: 500-line preview of the source data.
- `assets/dashboard.png`: the dashboard as it opens.
- [report-wholesale-market-dashboard.pdf](report-wholesale-market-dashboard.pdf): the written analysis, 5 pages. Where the revenue comes from by branch, department, group and item, with the method and the limits.
- `analysis-wholesale-market-dashboard.py`: recomputes every figure in the report from the raw sheet.
