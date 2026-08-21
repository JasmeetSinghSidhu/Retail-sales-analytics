"""
build_excel_dashboard.py
Builds Retail_Sales_Dashboard.xlsx:
  - RawData sheet: full cleaned transaction table (Excel Table)
  - Dashboard sheet: KPI cards, SUMIFS-driven summary tables, native charts,
    and an interactive Region dropdown (data validation) that filters a KPI.
All formulas are live (SUMIFS/COUNTIFS/AVERAGEIFS) - nothing hardcoded.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.worksheet.datavalidation import DataValidation

NAVY = "1F3864"
LIGHTBLUE = "DCE6F1"
WHITE_FONT = Font(color="FFFFFF", bold=True, name="Calibri", size=11)
TITLE_FONT = Font(color=NAVY, bold=True, name="Calibri", size=16)
HEADER_FILL = PatternFill("solid", fgColor=NAVY)
KPI_FILL = PatternFill("solid", fgColor=LIGHTBLUE)
BOLD = Font(bold=True, name="Calibri", size=11)
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

df = pd.read_csv("data/retail_sales_clean.csv")

wb = Workbook()

# ============================================================
# SHEET 1: RawData
# ============================================================
ws_raw = wb.active
ws_raw.title = "RawData"

headers = list(df.columns)
ws_raw.append(headers)
for _, row in df.iterrows():
    ws_raw.append(list(row))

n_rows = len(df) + 1
n_cols = len(headers)
last_col_letter = get_column_letter(n_cols)

for c in range(1, n_cols + 1):
    cell = ws_raw.cell(row=1, column=c)
    cell.font = WHITE_FONT
    cell.fill = HEADER_FILL
    cell.alignment = Alignment(horizontal="center")

table_ref = f"A1:{last_col_letter}{n_rows}"
tbl = Table(displayName="SalesTable", ref=table_ref)
tbl.tableStyleInfo = TableStyleInfo(
    name="TableStyleMedium9", showRowStripes=True, showFirstColumn=False
)
ws_raw.add_table(tbl)

col_widths = [10, 12, 10, 15, 16, 10, 11, 11, 12, 10, 12, 9]
for i, w in enumerate(col_widths, start=1):
    ws_raw.column_dimensions[get_column_letter(i)].width = w

# column letters for formula references
col_letter = {name: get_column_letter(i + 1) for i, name in enumerate(headers)}

# ============================================================
# SHEET 2: Dashboard
# ============================================================
ws = wb.create_sheet("Dashboard")
ws.sheet_view.showGridLines = False

ws["B2"] = "RETAIL SALES PERFORMANCE DASHBOARD"
ws["B2"].font = TITLE_FONT
ws.merge_cells("B2:J2")

# ---------- KPI CARDS ----------
kpi_labels = ["Total Revenue (₹)", "Total Profit (₹)", "Total Orders", "Avg Order Value (₹)"]
kpi_formulas = [
    f"=ROUND(SUM(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows}),0)",
    f"=ROUND(SUM(RawData!{col_letter['Profit']}2:{col_letter['Profit']}{n_rows}),0)",
    f"=COUNTA(RawData!{col_letter['OrderID']}2:{col_letter['OrderID']}{n_rows})",
    f"=ROUND(AVERAGE(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows}),0)",
]
start_col = 2  # column B
for i, (label, formula) in enumerate(zip(kpi_labels, kpi_formulas)):
    c = start_col + i * 2
    col1 = get_column_letter(c)
    col2 = get_column_letter(c + 1)
    ws.merge_cells(f"{col1}4:{col2}4")
    ws.merge_cells(f"{col1}5:{col2}5")
    cell_label = ws[f"{col1}4"]
    cell_label.value = label
    cell_label.font = Font(bold=True, color="FFFFFF", size=10, name="Calibri")
    cell_label.fill = HEADER_FILL
    cell_label.alignment = Alignment(horizontal="center")
    cell_val = ws[f"{col1}5"]
    cell_val.value = formula
    cell_val.font = Font(bold=True, size=14, name="Calibri", color=NAVY)
    cell_val.fill = KPI_FILL
    cell_val.alignment = Alignment(horizontal="center")
    for row in (4, 5):
        for cc in (c, c + 1):
            ws.cell(row=row, column=cc).border = BORDER

# ---------- REGION SUMMARY (SUMIFS) ----------
ws["B8"] = "Revenue & Profit by Region"
ws["B8"].font = BOLD
regions = sorted(df["Region"].unique())
ws.append([])  # spacer (not used, we place directly by cell refs)
r0 = 9
ws.cell(row=r0, column=2, value="Region").font = BOLD
ws.cell(row=r0, column=3, value="Revenue").font = BOLD
ws.cell(row=r0, column=4, value="Profit").font = BOLD
for i, reg in enumerate(regions):
    r = r0 + 1 + i
    ws.cell(row=r, column=2, value=reg)
    ws.cell(row=r, column=3,
            value=f"=ROUND(SUMIFS(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows},"
                  f"RawData!{col_letter['Region']}2:{col_letter['Region']}{n_rows},B{r}),0)")
    ws.cell(row=r, column=4,
            value=f"=ROUND(SUMIFS(RawData!{col_letter['Profit']}2:{col_letter['Profit']}{n_rows},"
                  f"RawData!{col_letter['Region']}2:{col_letter['Region']}{n_rows},B{r}),0)")
region_last_row = r0 + len(regions)

# ---------- CATEGORY SUMMARY (SUMIFS) ----------
ws["F8"] = "Revenue by Category"
ws["F8"].font = BOLD
categories = sorted(df["Category"].unique())
c0 = 9
ws.cell(row=c0, column=6, value="Category").font = BOLD
ws.cell(row=c0, column=7, value="Revenue").font = BOLD
for i, cat in enumerate(categories):
    r = c0 + 1 + i
    ws.cell(row=r, column=6, value=cat)
    ws.cell(row=r, column=7,
            value=f"=ROUND(SUMIFS(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows},"
                  f"RawData!{col_letter['Category']}2:{col_letter['Category']}{n_rows},F{r}),0)")
category_last_row = c0 + len(categories)

# ---------- MONTHLY TREND (SUMIFS) ----------
ws["B17"] = "Monthly Revenue Trend"
ws["B17"].font = BOLD
months = sorted(df["Month"].unique())
m0 = 18
ws.cell(row=m0, column=2, value="Month").font = BOLD
ws.cell(row=m0, column=3, value="Revenue").font = BOLD
for i, mo in enumerate(months):
    r = m0 + 1 + i
    ws.cell(row=r, column=2, value=mo)
    ws.cell(row=r, column=3,
            value=f"=ROUND(SUMIFS(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows},"
                  f"RawData!{col_letter['Month']}2:{col_letter['Month']}{n_rows},B{r}),0)")
month_last_row = m0 + len(months)

# ---------- CUSTOMER TYPE (SUMIFS) ----------
ws["F17"] = "Revenue by Customer Type"
ws["F17"].font = BOLD
cust_types = sorted(df["CustomerType"].unique())
ct0 = 18
ws.cell(row=ct0, column=6, value="CustomerType").font = BOLD
ws.cell(row=ct0, column=7, value="Revenue").font = BOLD
for i, ct in enumerate(cust_types):
    r = ct0 + 1 + i
    ws.cell(row=r, column=6, value=ct)
    ws.cell(row=r, column=7,
            value=f"=ROUND(SUMIFS(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows},"
                  f"RawData!{col_letter['CustomerType']}2:{col_letter['CustomerType']}{n_rows},F{r}),0)")
cust_last_row = ct0 + len(cust_types)

# ---------- INTERACTIVE REGION FILTER (Data Validation dropdown) ----------
ws["L4"] = "Select Region:"
ws["L4"].font = BOLD
ws["M4"] = regions[0]
ws["M4"].fill = PatternFill("solid", fgColor="FFF2CC")
ws["M4"].border = BORDER
dv = DataValidation(type="list", formula1=f'"{",".join(regions)}"', allow_blank=False)
ws.add_data_validation(dv)
dv.add(ws["M4"])

ws["L5"] = "Region Revenue:"
ws["L5"].font = BOLD
ws["M5"] = (f"=ROUND(SUMIFS(RawData!{col_letter['Revenue']}2:{col_letter['Revenue']}{n_rows},"
            f"RawData!{col_letter['Region']}2:{col_letter['Region']}{n_rows},M4),0)")
ws["M5"].font = Font(bold=True, color=NAVY, size=12)

# ============================================================
# CHARTS
# ============================================================
# Bar: Region Revenue
bar1 = BarChart()
bar1.title = "Revenue by Region"
bar1.y_axis.title = "Revenue (₹)"
data = Reference(ws, min_col=3, min_row=r0, max_row=region_last_row)
cats = Reference(ws, min_col=2, min_row=r0 + 1, max_row=region_last_row)
bar1.add_data(data, titles_from_data=True)
bar1.set_categories(cats)
bar1.width, bar1.height = 12, 7
ws.add_chart(bar1, "B23")

# Bar: Category Revenue
bar2 = BarChart()
bar2.title = "Revenue by Category"
bar2.y_axis.title = "Revenue (₹)"
data2 = Reference(ws, min_col=7, min_row=c0, max_row=category_last_row)
cats2 = Reference(ws, min_col=6, min_row=c0 + 1, max_row=category_last_row)
bar2.add_data(data2, titles_from_data=True)
bar2.set_categories(cats2)
bar2.width, bar2.height = 12, 7
ws.add_chart(bar2, "F23")

# Line: Monthly Trend
line1 = LineChart()
line1.title = "Monthly Revenue Trend"
line1.y_axis.title = "Revenue (₹)"
data3 = Reference(ws, min_col=3, min_row=m0, max_row=month_last_row)
cats3 = Reference(ws, min_col=2, min_row=m0 + 1, max_row=month_last_row)
line1.add_data(data3, titles_from_data=True)
line1.set_categories(cats3)
line1.width, line1.height = 12, 7
ws.add_chart(line1, "B40")

# Pie: Customer Type
pie1 = PieChart()
pie1.title = "Revenue Share: New vs Returning"
data4 = Reference(ws, min_col=7, min_row=ct0, max_row=cust_last_row)
cats4 = Reference(ws, min_col=6, min_row=ct0 + 1, max_row=cust_last_row)
pie1.add_data(data4, titles_from_data=True)
pie1.set_categories(cats4)
pie1.width, pie1.height = 12, 7
ws.add_chart(pie1, "F40")

# Column widths for dashboard sheet
for col, width in zip("ABCDEFGHIJKLM", [3, 14, 12, 12, 3, 16, 12, 3, 3, 3, 3, 14, 12]):
    ws.column_dimensions[col].width = width

wb.save("Retail_Sales_Dashboard.xlsx")
print("Workbook saved.")
