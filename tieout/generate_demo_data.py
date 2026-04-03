"""
Generate 4 demo Excel files for TieOut hackathon demo.

Company: Acme SaaS Corp, FY2025, ~$4-5M revenue SaaS business.

Planted discrepancies:
1. Revenue ($4.2M on IS) vs bank deposits ($3.8M) - $400K gap
2. AP on BS ($200K) vs AP aging total ($350K) - $150K gap
3. 90+ day AP aging concentration ($95K / $350K = 27%) - liquidity stress
"""

import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side, numbers
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "demo_data"
OUTPUT_DIR.mkdir(exist_ok=True)

# Shared styles
HEADER_FONT = Font(bold=True, size=12)
TITLE_FONT = Font(bold=True, size=14)
MONEY_FORMAT = '#,##0'
SUBTOTAL_FONT = Font(bold=True, size=11)
THIN_BORDER = Border(bottom=Side(style="thin"))
DOUBLE_BORDER = Border(bottom=Side(style="double"))
GRAY_FILL = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")


def style_header_row(ws, row, max_col=3):
    for col in range(1, max_col + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = HEADER_FONT
        cell.fill = GRAY_FILL
        cell.alignment = Alignment(horizontal="center")


def write_line(ws, row, label, value, is_subtotal=False, is_total=False):
    ws.cell(row=row, column=1, value=label)
    cell = ws.cell(row=row, column=2, value=value)
    cell.number_format = MONEY_FORMAT
    if is_subtotal:
        ws.cell(row=row, column=1).font = SUBTOTAL_FONT
        cell.font = SUBTOTAL_FONT
        cell.border = THIN_BORDER
    if is_total:
        ws.cell(row=row, column=1).font = Font(bold=True, size=12)
        cell.font = Font(bold=True, size=12)
        cell.border = DOUBLE_BORDER


def generate_income_statement():
    """
    Income Statement for Acme SaaS Corp, FY2025.
    Revenue: $4,200,000 (this is the number the bank statement will NOT match)
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Income Statement"
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 18

    ws.cell(row=1, column=1, value="Acme SaaS Corp").font = TITLE_FONT
    ws.cell(row=2, column=1, value="Income Statement").font = HEADER_FONT
    ws.cell(row=3, column=1, value="For the Year Ended December 31, 2025")

    row = 5
    style_header_row(ws, row, 2)
    ws.cell(row=row, column=1, value="Account")
    ws.cell(row=row, column=2, value="FY2025")

    row = 7
    ws.cell(row=row, column=1, value="Revenue").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Subscription Revenue", 3_570_000); row += 1
    write_line(ws, row, "  Professional Services", 420_000); row += 1
    write_line(ws, row, "  Setup & Onboarding Fees", 210_000); row += 1
    write_line(ws, row, "Total Revenue", 4_200_000, is_subtotal=True); row += 2

    ws.cell(row=row, column=1, value="Cost of Goods Sold").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Cloud Infrastructure (AWS)", 840_000); row += 1
    write_line(ws, row, "  Customer Support", 630_000); row += 1
    write_line(ws, row, "  Third-party Licenses", 420_000); row += 1
    write_line(ws, row, "  Payment Processing", 210_000); row += 1
    write_line(ws, row, "Total COGS", 2_100_000, is_subtotal=True); row += 2

    write_line(ws, row, "Gross Profit", 2_100_000, is_subtotal=True); row += 2

    ws.cell(row=row, column=1, value="Operating Expenses").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Sales & Marketing", 672_000); row += 1
    write_line(ws, row, "  Research & Development", 588_000); row += 1
    write_line(ws, row, "  General & Administrative", 336_000); row += 1
    write_line(ws, row, "  Depreciation & Amortization", 84_000); row += 1
    write_line(ws, row, "Total Operating Expenses", 1_680_000, is_subtotal=True); row += 2

    write_line(ws, row, "Operating Income (EBIT)", 420_000, is_subtotal=True); row += 2

    write_line(ws, row, "  Interest Expense", -25_000); row += 1
    write_line(ws, row, "  Other Income", 5_000); row += 1
    write_line(ws, row, "Income Before Tax", 400_000, is_subtotal=True); row += 2

    write_line(ws, row, "  Income Tax Expense (5%)", -20_000); row += 2

    write_line(ws, row, "Net Income", 380_000, is_total=True)

    wb.save(OUTPUT_DIR / "income_statement.xlsx")
    print("Created: income_statement.xlsx")
    print(f"  Revenue: $4,200,000 | Net Income: $380,000")


def generate_balance_sheet():
    """
    Balance Sheet for Acme SaaS Corp, Dec 31 2025.
    AP shown as $200,000 (the aging report will show $350,000 - discrepancy #2)
    Retained Earnings delta = $380,000 (matches Net Income - consistent)
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Balance Sheet"
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 18

    ws.cell(row=1, column=1, value="Acme SaaS Corp").font = TITLE_FONT
    ws.cell(row=2, column=1, value="Balance Sheet").font = HEADER_FONT
    ws.cell(row=3, column=1, value="As of December 31, 2025")

    row = 5
    style_header_row(ws, row, 2)
    ws.cell(row=row, column=1, value="Account")
    ws.cell(row=row, column=2, value="Dec 31, 2025")

    # ASSETS
    row = 7
    ws.cell(row=row, column=1, value="ASSETS").font = SUBTOTAL_FONT
    row += 1
    ws.cell(row=row, column=1, value="Current Assets").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Cash and Cash Equivalents", 1_200_000); row += 1
    write_line(ws, row, "  Accounts Receivable", 450_000); row += 1
    write_line(ws, row, "  Prepaid Expenses", 85_000); row += 1
    write_line(ws, row, "  Other Current Assets", 30_000); row += 1
    write_line(ws, row, "Total Current Assets", 1_765_000, is_subtotal=True); row += 2

    ws.cell(row=row, column=1, value="Non-Current Assets").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Property & Equipment, net", 250_000); row += 1
    write_line(ws, row, "  Intangible Assets", 120_000); row += 1
    write_line(ws, row, "  Other Non-Current Assets", 45_000); row += 1
    write_line(ws, row, "Total Non-Current Assets", 415_000, is_subtotal=True); row += 2

    write_line(ws, row, "TOTAL ASSETS", 2_180_000, is_total=True); row += 3

    # LIABILITIES
    ws.cell(row=row, column=1, value="LIABILITIES & EQUITY").font = SUBTOTAL_FONT
    row += 1
    ws.cell(row=row, column=1, value="Current Liabilities").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Accounts Payable", 200_000); row += 1  # DISCREPANCY: aging will show $350K
    write_line(ws, row, "  Accrued Expenses", 180_000); row += 1
    write_line(ws, row, "  Deferred Revenue", 320_000); row += 1
    write_line(ws, row, "  Current Portion of Debt", 50_000); row += 1
    write_line(ws, row, "Total Current Liabilities", 750_000, is_subtotal=True); row += 2

    ws.cell(row=row, column=1, value="Non-Current Liabilities").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Long-term Debt", 200_000); row += 1
    write_line(ws, row, "Total Non-Current Liabilities", 200_000, is_subtotal=True); row += 2

    write_line(ws, row, "Total Liabilities", 950_000, is_subtotal=True); row += 2

    # EQUITY
    ws.cell(row=row, column=1, value="Stockholders' Equity").font = SUBTOTAL_FONT
    row += 1
    write_line(ws, row, "  Common Stock", 500_000); row += 1
    write_line(ws, row, "  Additional Paid-In Capital", 350_000); row += 1
    # RE = prior year $0 + NI $380K = $380K (matches IS net income - CONSISTENT)
    write_line(ws, row, "  Retained Earnings", 380_000); row += 1
    write_line(ws, row, "Total Stockholders' Equity", 1_230_000, is_subtotal=True); row += 2

    write_line(ws, row, "TOTAL LIABILITIES & EQUITY", 2_180_000, is_total=True)

    wb.save(OUTPUT_DIR / "balance_sheet.xlsx")
    print("Created: balance_sheet.xlsx")
    print(f"  AP: $200,000 | Retained Earnings: $380,000 | Total: $2,180,000")


def generate_bank_statements():
    """
    Bank Statement Summary for Acme SaaS Corp, FY2025.
    Total deposits: $3,800,000 (vs revenue of $4,200,000 - DISCREPANCY #1: $400K gap)
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bank Statement Summary"
    ws.column_dimensions["A"].width = 25
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 18
    ws.column_dimensions["D"].width = 18

    ws.cell(row=1, column=1, value="First National Bank").font = TITLE_FONT
    ws.cell(row=2, column=1, value="Account: Acme SaaS Corp - Operating Account").font = HEADER_FONT
    ws.cell(row=3, column=1, value="Account #: ****4782")
    ws.cell(row=4, column=1, value="Statement Period: January 1 - December 31, 2025")

    row = 6
    style_header_row(ws, row, 4)
    ws.cell(row=row, column=1, value="Month")
    ws.cell(row=row, column=2, value="Deposits")
    ws.cell(row=row, column=3, value="Withdrawals")
    ws.cell(row=row, column=4, value="Ending Balance")

    # Monthly data that totals to $3.8M in deposits (NOT $4.2M)
    months = [
        ("January 2025",   280_000, 310_000,   970_000),
        ("February 2025",  295_000, 285_000,   980_000),
        ("March 2025",     310_000, 320_000,   970_000),
        ("April 2025",     320_000, 290_000, 1_000_000),
        ("May 2025",       335_000, 340_000,   995_000),
        ("June 2025",      340_000, 310_000, 1_025_000),
        ("July 2025",      315_000, 330_000, 1_010_000),
        ("August 2025",    300_000, 290_000, 1_020_000),
        ("September 2025", 325_000, 315_000, 1_030_000),
        ("October 2025",   330_000, 340_000, 1_020_000),
        ("November 2025",  310_000, 295_000, 1_035_000),
        ("December 2025",  340_000, 335_000, 1_040_000),
    ]

    row = 7
    total_deposits = 0
    total_withdrawals = 0
    for month, deposits, withdrawals, balance in months:
        ws.cell(row=row, column=1, value=month)
        ws.cell(row=row, column=2, value=deposits).number_format = MONEY_FORMAT
        ws.cell(row=row, column=3, value=withdrawals).number_format = MONEY_FORMAT
        ws.cell(row=row, column=4, value=balance).number_format = MONEY_FORMAT
        total_deposits += deposits
        total_withdrawals += withdrawals
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="TOTAL").font = SUBTOTAL_FONT
    ws.cell(row=row, column=2, value=total_deposits).number_format = MONEY_FORMAT
    ws.cell(row=row, column=2).font = SUBTOTAL_FONT
    ws.cell(row=row, column=2).border = DOUBLE_BORDER
    ws.cell(row=row, column=3, value=total_withdrawals).number_format = MONEY_FORMAT
    ws.cell(row=row, column=3).font = SUBTOTAL_FONT
    ws.cell(row=row, column=3).border = DOUBLE_BORDER

    row += 2
    ws.cell(row=row, column=1, value="Opening Balance (Jan 1, 2025)")
    ws.cell(row=row, column=2, value=1_000_000).number_format = MONEY_FORMAT
    row += 1
    ws.cell(row=row, column=1, value="Closing Balance (Dec 31, 2025)")
    ws.cell(row=row, column=2, value=1_040_000).number_format = MONEY_FORMAT

    wb.save(OUTPUT_DIR / "bank_statements.xlsx")
    print("Created: bank_statements.xlsx")
    print(f"  Total Deposits: ${total_deposits:,} (gap vs revenue: ${4_200_000 - total_deposits:,})")


def generate_ap_aging():
    """
    AP Aging Report for Acme SaaS Corp, Dec 31 2025.
    Total: $350,000 (vs BS AP of $200,000 - DISCREPANCY #2: $150K gap)
    90+ days: $95,000 (27% concentration - DISCREPANCY #3: liquidity stress)
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "AP Aging"
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 15
    ws.column_dimensions["C"].width = 15
    ws.column_dimensions["D"].width = 15
    ws.column_dimensions["E"].width = 15
    ws.column_dimensions["F"].width = 15
    ws.column_dimensions["G"].width = 15

    ws.cell(row=1, column=1, value="Acme SaaS Corp").font = TITLE_FONT
    ws.cell(row=2, column=1, value="Accounts Payable Aging Report").font = HEADER_FONT
    ws.cell(row=3, column=1, value="As of December 31, 2025")

    row = 5
    style_header_row(ws, row, 7)
    headers = ["Vendor", "Current", "1-30 Days", "31-60 Days", "61-90 Days", "90+ Days", "Total"]
    for col, h in enumerate(headers, 1):
        ws.cell(row=row, column=col, value=h)

    # Vendor detail with amounts that sum to $350K total, $95K in 90+ days
    vendors = [
        ("AWS (Cloud Infrastructure)",  45_000, 12_000,  8_000,  5_000, 15_000,  85_000),
        ("Salesforce (CRM License)",    18_000,  6_000,  4_000,  3_000, 25_000,  56_000),
        ("Google Cloud Platform",       22_000,  8_000,  5_000,  0,     10_000,  45_000),
        ("Acme Legal Services",          5_000,  3_000,  7_000, 10_000, 20_000,  45_000),
        ("DataDog (Monitoring)",        15_000,  5_000,  3_000,  2_000,  0,      25_000),
        ("WeWork (Office Space)",       10_000,  8_000,  6_000,  4_000, 10_000,  38_000),
        ("Stripe (Payment Processing)",  8_000,  4_000,  2_000,  0,      0,      14_000),
        ("HubSpot (Marketing)",         12_000,  5_000,  3_000,  0,     15_000,  35_000),
        ("Misc Other Vendors",           4_000,  2_000,  1_000,  0,      0,       7_000),
    ]

    row = 6
    totals = [0, 0, 0, 0, 0, 0]
    for vendor_name, current, d30, d60, d90, d90plus, total in vendors:
        ws.cell(row=row, column=1, value=vendor_name)
        vals = [current, d30, d60, d90, d90plus, total]
        for col, val in enumerate(vals, 2):
            ws.cell(row=row, column=col, value=val).number_format = MONEY_FORMAT
        for i, v in enumerate(vals):
            totals[i] += v
        row += 1

    row += 1
    ws.cell(row=row, column=1, value="TOTAL").font = SUBTOTAL_FONT
    for col, val in enumerate(totals, 2):
        cell = ws.cell(row=row, column=col, value=val)
        cell.number_format = MONEY_FORMAT
        cell.font = SUBTOTAL_FONT
        cell.border = DOUBLE_BORDER

    row += 2
    ws.cell(row=row, column=1, value="Aging Summary").font = HEADER_FONT
    row += 1
    ws.cell(row=row, column=1, value="Current (not yet due)")
    ws.cell(row=row, column=2, value=totals[0]).number_format = MONEY_FORMAT
    row += 1
    ws.cell(row=row, column=1, value="1-30 Days Past Due")
    ws.cell(row=row, column=2, value=totals[1]).number_format = MONEY_FORMAT
    row += 1
    ws.cell(row=row, column=1, value="31-60 Days Past Due")
    ws.cell(row=row, column=2, value=totals[2]).number_format = MONEY_FORMAT
    row += 1
    ws.cell(row=row, column=1, value="61-90 Days Past Due")
    ws.cell(row=row, column=2, value=totals[3]).number_format = MONEY_FORMAT
    row += 1
    ws.cell(row=row, column=1, value="90+ Days Past Due")
    ws.cell(row=row, column=2, value=totals[4]).number_format = MONEY_FORMAT
    ws.cell(row=row, column=1).font = Font(bold=True, color="CC0000")
    ws.cell(row=row, column=2).font = Font(bold=True, color="CC0000")
    row += 1
    ws.cell(row=row, column=1, value="Total Outstanding AP")
    ws.cell(row=row, column=2, value=totals[5]).number_format = MONEY_FORMAT
    ws.cell(row=row, column=1).font = SUBTOTAL_FONT
    ws.cell(row=row, column=2).font = SUBTOTAL_FONT

    wb.save(OUTPUT_DIR / "ap_aging.xlsx")
    print("Created: ap_aging.xlsx")
    print(f"  Total AP: ${totals[5]:,} | 90+ Days: ${totals[4]:,} ({totals[4]/totals[5]*100:.0f}%)")


if __name__ == "__main__":
    print("Generating TieOut demo data for Acme SaaS Corp, FY2025...\n")
    generate_income_statement()
    generate_balance_sheet()
    generate_bank_statements()
    generate_ap_aging()
    print("\nDone! All files in:", OUTPUT_DIR)
    print("\nPlanted discrepancies:")
    print("  1. Revenue ($4,200,000) vs Bank Deposits ($3,800,000) = $400K gap")
    print("  2. BS AP ($200,000) vs AP Aging Total ($350,000) = $150K gap")
    print("  3. AP 90+ day concentration = 27% of total = liquidity stress")
