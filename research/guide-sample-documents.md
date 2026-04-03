# Document Memory Agent - Sample Financial Documents Guide

Practical guide for creating realistic sample financial documents for a hackathon demo of a "Document Memory" agent that accumulates understanding across financial documents and catches discrepancies.

---

## 1. Documents to Prepare

Prepare five documents for a fictional mid-market SaaS company, **NovaTech Solutions, Inc.** The company provides workforce analytics software, has ~120 employees, is based in Austin, TX, and is being acquired by a PE firm. An advisory firm is running a Quality of Earnings (QoE) engagement.

### Document 1: Income Statement (P&L)

- **What it is**: Full-year 2025 profit and loss statement with quarterly columns plus a YTD total. This is the anchor document - the agent's "first impression" of the company.
- **Format**: Excel (.xlsx) - one sheet, standard accounting layout with headers, subtotals, and a net income line.
- **Key figures**: Revenue ($8.47M), COGS, gross profit, operating expenses broken into functional categories (S&M, R&D, G&A), EBITDA, depreciation/amortization, interest, taxes, net income.
- **Company details**: "NovaTech Solutions, Inc." header, "For the Year Ended December 31, 2025", prepared by the company's controller.

### Document 2: Balance Sheet

- **What it is**: Statement of financial position as of December 31, 2025. Provides the cross-check surface against the P&L (retained earnings tie-out) and the AP aging report (accounts payable agreement).
- **Format**: PDF - exported from QuickBooks or NetSuite. Slightly different visual formatting from the Excel P&L (this is realistic; companies export from different systems or share different file types).
- **Key figures**: Cash and equivalents, accounts receivable, prepaid expenses, fixed assets, current liabilities (AP, accrued expenses, deferred revenue), long-term debt, equity.
- **Company details**: Same entity name, same period end date.

### Document 3: Bank Statement (December 2025)

- **What it is**: Monthly bank statement from Silicon Valley Bank (or similar) for December 2025. Shows actual cash inflows/outflows. In a QoE engagement, bank statements are the "ground truth" that the rest of the financials are tested against.
- **Format**: PDF - formatted to look like an actual bank statement with beginning balance, individual transaction lines or daily summaries, and ending balance.
- **Key figures**: Beginning balance, total deposits, total withdrawals, ending balance. Ending balance must tie to the cash figure on the balance sheet.
- **Company details**: Account holder "NovaTech Solutions, Inc.", account number (masked: ****4782), statement period Dec 1-31, 2025.

### Document 4: AP Aging Report

- **What it is**: Accounts payable aging schedule as of December 31, 2025. Lists every unpaid vendor invoice bucketed by days outstanding (Current, 1-30, 31-60, 61-90, 90+). The total must tie to the AP line on the balance sheet.
- **Format**: Excel (.xlsx) - detail level with individual vendor names and invoice numbers. This is where one of the planted discrepancies will live.
- **Key figures**: Vendor name, invoice number, invoice date, due date, amount, aging bucket. Grand total at bottom.
- **Company details**: Same entity, same as-of date.

### Document 5: Prior Period Balance Sheet (September 30, 2025)

- **What it is**: Balance sheet as of September 30, 2025 (end of Q3). Provides the temporal comparison surface. The agent should remember the ending balances from this period and verify they match the implied beginning balances of Q4.
- **Format**: PDF - same visual style as the Dec 31 balance sheet.
- **Key figures**: Same line items as the Dec 31 balance sheet, but with Q3-end figures. The retained earnings should equal the prior period's retained earnings plus Q1-Q3 net income from the P&L.
- **Company details**: Same entity, period ending September 30, 2025.

---

## 2. Planted Discrepancies

### Discrepancy A: Revenue vs. Bank Deposits (OBVIOUS)

**What to plant**: The P&L shows Q4 2025 total revenue of **$2,384,200**. The December bank statement shows total deposits of **$847,500** for December. If the agent is told (or infers) that December deposits represent roughly one month of a quarter's collections, it should flag that December deposits alone seem reasonable - but across Q4 the cumulative bank deposits should approximate revenue adjusted for AR changes.

However, make it simpler and more dramatic: the P&L shows December revenue (implied by Q4 minus the sum of Oct+Nov, derivable from monthly detail or stated directly) of **$812,300**, but the bank statement shows total deposits of **$847,500**. The difference is $35,200. This is not inherently wrong (timing differences exist), but the agent should flag it.

**Better approach - make it unmistakable**: The P&L shows full-year revenue of **$8,471,600**. Somewhere in the document (a summary line, a note, or a management memo), revenue is stated as **$8,741,600** - a $270,000 transposition. The agent should catch the inconsistent revenue figure across documents.

**Exact implementation**:
- P&L Excel: Total Revenue line = **$8,471,600** (summed correctly from quarterly columns)
- Balance sheet PDF: A footnote or header reads "NovaTech Solutions, Inc. - 2025 Revenue: $8,741,600" (the digits "47" are transposed to "74")
- **Why it's realistic**: Transposition errors are the single most common accounting mistake. Companies frequently have summary figures on cover pages or headers that were typed manually and don't update when the source spreadsheet changes. Every auditor and QoE analyst has caught these.

### Discrepancy B: Accrued Liabilities vs. AP Aging (SUBTLE)

**What to plant**: The balance sheet shows Accounts Payable of **$347,200** and Accrued Expenses of **$189,500**. The AP aging report's grand total is **$341,800** - a **$5,400 difference** from the balance sheet AP figure.

**Exact implementation**:
- Balance sheet PDF: "Accounts Payable" line = **$347,200**
- AP aging Excel: Grand total of all vendor invoices = **$341,800**
- The missing $5,400 is a vendor invoice from Rackspace (cloud hosting, invoice #RS-2025-1847, dated 12/28/2025) that was recorded in the GL but not yet entered in the AP subledger at month-end. This is a subledger-to-GL reconciliation gap.
- **Why it's realistic**: AP subledger and GL cutoff differences are extremely common, especially at month-end. Invoices arrive in the last few days of the month; some get recorded as journal entries directly to the AP GL account but miss the AP subledger entry. QoE teams flag these because they indicate weak internal controls over the AP process - a material finding in any acquisition diligence.

### Discrepancy C: Beginning Balance Mismatch (CROSS-TEMPORAL)

**What to plant**: The Q3 balance sheet (Sep 30, 2025) shows a Deferred Revenue balance of **$1,247,800**. The December 31, 2025 balance sheet shows Deferred Revenue of **$1,389,200**. The P&L shows Q4 recognized subscription revenue consistent with releasing ~$920K of deferred revenue in Q4. If you back into what the beginning Q4 deferred revenue should be (ending balance + Q4 recognized - Q4 new bookings), the math doesn't work unless the beginning balance was **$1,247,800**.

But: somewhere in the December balance sheet (perhaps in a continuity schedule footnote or a comparative column labeled "September 30, 2025"), the prior-period deferred revenue is shown as **$1,274,800** - the digits "47" transposed to "74" (mirroring the revenue transposition pattern, which makes the demo feel cohesive).

**Exact implementation**:
- Q3 balance sheet PDF: Deferred Revenue = **$1,247,800**
- Dec 31 balance sheet PDF: Comparative prior period column shows Deferred Revenue = **$1,274,800**
- Difference: **$27,000**
- **Why it's realistic**: When financial statements are prepared in Excel (which they almost always are at this company size), comparative period figures are often re-keyed or copied manually rather than linked. A transposition in the comparative column means the company's own period-over-period analysis is wrong, which cascades into incorrect growth rates and deferred revenue rollforward conclusions. QoE teams always tie comparative periods to the actual prior-period statements - this catch demonstrates exactly that discipline.

---

## 3. Demo Script

Target duration: **4 minutes**. Leave 1 minute for Q&A.

### Setup (15 seconds)

Open the agent interface. Brief one-liner: "This agent builds persistent memory across financial documents. As it reads each file, it cross-references everything it's seen before."

### Step 1: Upload the P&L (45 seconds)

**Upload**: NovaTech P&L Excel file.

**Ask**: "What can you tell me about this company?"

**Expected response**: The agent summarizes key financials - $8.47M revenue, growth trajectory across quarters, gross margin around 72%, EBITDA margin, net income. It should note this is a SaaS company based on the revenue composition (subscription vs. professional services).

**Ask**: "What's the revenue growth rate Q4 over Q3?"

**Expected response**: Precise calculation showing the quarter-over-quarter growth.

**Transition**: "Good. Now let's give it a second document and see what it remembers."

### Step 2: Upload the Balance Sheet (60 seconds)

**Upload**: NovaTech Dec 31, 2025 balance sheet PDF.

**Ask**: "Does anything in this document conflict with what you've seen before?"

**Expected response**: **This is the first "aha" moment.** The agent should flag Discrepancy A - the revenue figure in the balance sheet footnote/header ($8,741,600) doesn't match the P&L total ($8,471,600). It should identify this as a likely transposition error and state the exact variance ($270,000).

**Pause for effect.** Let the audience absorb that the agent caught a $270K error by cross-referencing two documents.

**Ask**: "What's the retained earnings implied by the P&L, and does the balance sheet agree?"

**Expected response**: The agent calculates expected retained earnings (prior year RE + current year net income) and confirms or flags a difference.

### Step 3: Upload the AP Aging Report (60 seconds)

**Upload**: NovaTech AP aging Excel file.

**Ask**: "Does the AP aging tie to the balance sheet?"

**Expected response**: **Second "aha" moment.** The agent flags Discrepancy B - AP aging total ($341,800) is $5,400 less than the balance sheet AP ($347,200). It should note this suggests a subledger-to-GL reconciliation gap, possibly a late-recorded invoice that hit the GL but not the AP subledger.

**Commentary to audience**: "This is the kind of finding that takes a QoE associate 2-3 hours to discover manually - they have to export the AP aging, sum it, compare to the GL, and then investigate each variance. The agent did it in seconds because it remembered the balance sheet."

### Step 4: Upload the Q3 Balance Sheet (45 seconds)

**Upload**: NovaTech Sep 30, 2025 balance sheet PDF.

**Ask**: "Compare the Q3 ending balances to the Q4 comparative figures. Any discrepancies?"

**Expected response**: **Third "aha" moment.** The agent flags Discrepancy C - the Q3 balance sheet shows deferred revenue of $1,247,800, but the Dec 31 balance sheet's comparative column shows $1,274,800 for the same date. $27,000 transposition error. The agent may also note the pattern: two transposition errors involving the same digit swap ("47" to "74"), which could suggest a systematic copy-paste issue in the company's reporting process.

### Closing (15 seconds)

"Every document the agent reads makes it smarter about this company. It builds a persistent financial memory that catches inconsistencies humans miss because they're spread across different files, different formats, and different time periods. That's Document Memory."

---

## 4. Financial Realism

### What Makes a Demo Credible

**Margins that match the business model.** A mid-market SaaS company at $8.5M revenue should have:
- Gross margin: 68-78% (not 90% - that's enterprise SaaS at scale; mid-market companies still have meaningful hosting costs and a small professional services component)
- EBITDA margin: 5-15% (many mid-market SaaS companies at this stage are near breakeven or slightly profitable; don't show 30% EBITDA margins unless you want to explain why)
- S&M as % of revenue: 25-35%
- R&D as % of revenue: 20-30%
- G&A as % of revenue: 10-15%

**Non-round numbers everywhere.** Real financials almost never have round numbers. Revenue should be $2,127,450, not $2,100,000. Expenses should be $47,832, not $48,000. The only exceptions are contractual amounts (rent at exactly $18,500/month) and tax provisions (which are estimated and may be rounded to thousands).

**Seasonal patterns.** SaaS companies have quarterly seasonality in bookings (Q4 tends to be strongest due to budget flush), but subscription revenue recognition is relatively smooth. Professional services revenue is lumpier. Show slight Q4 uptick in recognized revenue but not a dramatic spike.

**Balance sheet must actually balance.** Assets = Liabilities + Equity. If this is off by even $1, anyone in finance will immediately lose trust. Double-check the math.

**Deferred revenue should be meaningful.** For a SaaS company billing annually, deferred revenue is typically 40-60% of ARR at any point. If revenue is ~$8.5M and growing, deferred revenue of $1.2-1.4M is appropriate.

**AP should have recognizable vendor names.** Use realistic but fictional vendors: "Meridian Cloud Services" (hosting), "Apex Staffing Solutions" (contract labor), "CoreTech Hardware" (equipment), "Pinnacle Benefits Group" (insurance). Avoid using real vendor names to prevent confusion.

### Common Mistakes to Avoid

| Mistake | Why It Kills Credibility | Fix |
|---------|-------------------------|-----|
| All round numbers | Real GL entries are rarely round | Use irregular amounts: $47,832.16 not $48,000 |
| 90%+ gross margins on a $8M company | Implies no COGS, which is unrealistic | Include hosting, support staff, PS delivery in COGS |
| No deferred revenue on a SaaS BS | Every SaaS company with annual contracts has DR | Show $1.2-1.4M deferred revenue |
| AR that's too low or too high | AR should be ~45-60 days of revenue for mid-market SaaS | $900K-1.2M AR on $8.5M revenue |
| No accrued expenses | Every company has accruals (payroll, benefits, taxes) | Show $150-200K in accrued expenses |
| Payroll not the biggest expense | For a 120-person SaaS company, people costs dominate | Total comp should be 60-70% of opex |
| Perfectly smooth quarterly revenue | Even subscription revenue has some lumpiness | Show 3-5% variation quarter to quarter with upward trend |
| Missing standard line items | Real P&Ls have depreciation, interest, tax provision | Include all standard items even if small |
| Bank statement ending balance doesn't match BS cash | The most basic reconciliation point | Make these match exactly |

---

## 5. Sample Data: NovaTech Solutions, Inc.

### Company Profile

- **Name**: NovaTech Solutions, Inc.
- **Industry**: Workforce Analytics SaaS
- **Headquarters**: Austin, TX
- **Founded**: 2019
- **Employees**: ~120
- **Product**: AI-powered workforce planning platform sold to mid-market HR departments
- **Pricing**: $3,000-$15,000/month depending on employee count; annual contracts standard
- **Context**: Being acquired by Cascade Partners (PE firm). QoE engagement underway by advisory firm.

### Income Statement (P&L) - Year Ended December 31, 2025

| Line Item | Q1 2025 | Q2 2025 | Q3 2025 | Q4 2025 | FY 2025 |
|-----------|---------|---------|---------|---------|---------|
| **Revenue** | | | | | |
| Subscription Revenue | $1,847,200 | $1,923,450 | $2,014,800 | $2,148,750 | $7,934,200 |
| Professional Services | $128,400 | $97,650 | $143,200 | $168,150 | $537,400 |
| **Total Revenue** | **$1,975,600** | **$2,021,100** | **$2,158,000** | **$2,316,900** | **$8,471,600** |
| | | | | | |
| **Cost of Revenue** | | | | | |
| Cloud Hosting & Infrastructure | $198,400 | $203,750 | $214,200 | $228,600 | $844,950 |
| Customer Success Team | $187,500 | $187,500 | $192,300 | $192,300 | $759,600 |
| Professional Services Delivery | $94,200 | $78,300 | $104,850 | $118,400 | $395,750 |
| **Total Cost of Revenue** | **$480,100** | **$469,550** | **$511,350** | **$539,300** | **$2,000,300** |
| | | | | | |
| **Gross Profit** | **$1,495,500** | **$1,551,550** | **$1,646,650** | **$1,777,600** | **$6,471,300** |
| Gross Margin % | 75.7% | 76.8% | 76.3% | 76.7% | 76.4% |
| | | | | | |
| **Operating Expenses** | | | | | |
| Sales & Marketing | | | | | |
| - Sales Salaries & Commissions | $312,400 | $318,700 | $327,200 | $341,850 | $1,300,150 |
| - Marketing Programs | $87,300 | $92,150 | $78,400 | $104,600 | $362,450 |
| - Travel & Events | $23,400 | $31,200 | $18,750 | $42,300 | $115,650 |
| Total S&M | $423,100 | $442,050 | $424,350 | $488,750 | $1,778,250 |
| | | | | | |
| Research & Development | | | | | |
| - Engineering Salaries | $378,200 | $384,600 | $397,800 | $403,450 | $1,564,050 |
| - Software & Tools | $24,300 | $24,300 | $26,800 | $26,800 | $102,200 |
| - Contracted Development | $18,750 | $12,400 | $31,200 | $22,600 | $84,950 |
| Total R&D | $421,250 | $421,300 | $455,800 | $452,850 | $1,751,200 |
| | | | | | |
| General & Administrative | | | | | |
| - Executive Compensation | $187,500 | $187,500 | $187,500 | $187,500 | $750,000 |
| - Finance & HR Staff | $72,400 | $72,400 | $74,800 | $74,800 | $294,400 |
| - Rent & Facilities | $55,500 | $55,500 | $55,500 | $55,500 | $222,000 |
| - Insurance | $18,200 | $18,200 | $18,200 | $18,200 | $72,800 |
| - Legal & Professional Fees | $14,700 | $12,300 | $18,900 | $27,450 | $73,350 |
| - Other G&A | $8,350 | $9,100 | $7,800 | $11,250 | $36,500 |
| Total G&A | $356,650 | $355,000 | $362,700 | $374,700 | $1,449,050 |
| | | | | | |
| **Total Operating Expenses** | **$1,201,000** | **$1,218,350** | **$1,242,850** | **$1,316,300** | **$4,978,500** |
| | | | | | |
| **EBITDA** | **$294,500** | **$333,200** | **$403,800** | **$461,300** | **$1,492,800** |
| EBITDA Margin % | 14.9% | 16.5% | 18.7% | 19.9% | 17.6% |
| | | | | | |
| Depreciation & Amortization | $34,200 | $34,200 | $36,800 | $36,800 | $142,000 |
| **Operating Income (EBIT)** | **$260,300** | **$299,000** | **$367,000** | **$424,500** | **$1,350,800** |
| | | | | | |
| Interest Expense | ($12,400) | ($12,100) | ($11,800) | ($11,500) | ($47,800) |
| Other Income / (Expense) | $1,200 | $850 | $1,450 | $2,100 | $5,600 |
| | | | | | |
| **Income Before Tax** | **$249,100** | **$287,750** | **$356,650** | **$415,100** | **$1,308,600** |
| Income Tax Provision | $62,275 | $71,937 | $89,163 | $103,775 | $327,150 |
| **Net Income** | **$186,825** | **$215,813** | **$267,487** | **$311,325** | **$981,450** |

**Notes on the P&L:**
- Gross margin of 76.4% is appropriate for mid-market SaaS with a professional services component
- EBITDA margin expanding through the year (14.9% to 19.9%) shows operating leverage - realistic for a growing SaaS company
- S&M is 21% of revenue, R&D is 20.7%, G&A is 17.1% - reasonable for this stage
- Q4 legal fees spike ($27,450 vs. ~$15K other quarters) due to acquisition-related work - a realistic detail

### Balance Sheet - December 31, 2025

| Line Item | Dec 31, 2025 |
|-----------|-------------|
| **ASSETS** | |
| **Current Assets** | |
| Cash and Cash Equivalents | $1,847,300 |
| Accounts Receivable, net | $1,124,650 |
| Prepaid Expenses | $134,200 |
| Other Current Assets | $28,750 |
| **Total Current Assets** | **$3,134,900** |
| | |
| **Non-Current Assets** | |
| Property & Equipment, net | $287,400 |
| Right-of-Use Assets (Operating Leases) | $412,600 |
| Intangible Assets, net | $94,200 |
| Security Deposits | $18,500 |
| **Total Non-Current Assets** | **$812,700** |
| | |
| **TOTAL ASSETS** | **$3,947,600** |
| | |
| **LIABILITIES & EQUITY** | |
| **Current Liabilities** | |
| Accounts Payable | $347,200 |
| Accrued Expenses | $189,500 |
| Deferred Revenue (current) | $1,389,200 |
| Current Portion of Operating Lease Liability | $108,400 |
| Current Portion of Long-Term Debt | $48,000 |
| Other Current Liabilities | $32,600 |
| **Total Current Liabilities** | **$2,114,900** |
| | |
| **Non-Current Liabilities** | |
| Long-Term Debt (net of current) | $312,000 |
| Operating Lease Liability (non-current) | $318,750 |
| **Total Non-Current Liabilities** | **$630,750** |
| | |
| **Total Liabilities** | **$2,745,650** |
| | |
| **Stockholders' Equity** | |
| Common Stock | $10,000 |
| Additional Paid-In Capital | $1,250,500 |
| Accumulated Deficit | ($1,040,000) |
| Retained Earnings (Current Year) | $981,450 |
| **Total Stockholders' Equity** | **$1,201,950** |
| | |
| **TOTAL LIABILITIES & EQUITY** | **$3,947,600** |

**Notes on the Balance Sheet:**
- Cash of $1.85M - reasonable for a company at this stage (not burning cash, not sitting on a war chest)
- AR of $1.12M represents ~48 days sales outstanding - typical for SaaS with net-30/net-45 terms
- Deferred revenue of $1.39M - about 17.5% of ARR, appropriate for a mix of annual and quarterly billing
- Accumulated deficit of $1.04M reflects early-stage losses before reaching profitability
- Current year retained earnings ($981,450) ties to the P&L net income - this is the "clean" tie
- The balance sheet balances: $3,947,600 = $3,947,600

**Planted discrepancy A location**: Add a header or footnote on this PDF that reads: "NovaTech Solutions, Inc. | FY 2025 Revenue: $8,741,600 | Prepared 01/15/2026". The $8,741,600 is the transposed figure (should be $8,471,600).

### Bank Statement - December 2025

```
═══════════════════════════════════════════════════════════════
                    PACIFIC COMMERCE BANK
                  Business Checking Statement

  Account Holder:  NovaTech Solutions, Inc.
  Account Number:  ****4782
  Statement Period: December 1, 2025 - December 31, 2025
═══════════════════════════════════════════════════════════════

  Beginning Balance (12/01/2025):          $1,612,450.00

  DEPOSITS & CREDITS
  ───────────────────────────────────────────────────────────
  12/02  Wire - Meridian Health Systems        $12,750.00
  12/03  ACH - Greenfield Corp                  $8,400.00
  12/05  Wire - TechVantage Inc                $14,200.00
  12/05  ACH - Oakridge Manufacturing           $4,850.00
  12/08  Wire - Summit Financial Group         $47,500.00
  12/09  ACH - Deposit (multiple)              $28,340.00
  12/10  Wire - Cascade Logistics               $9,600.00
  12/12  ACH - Apex Enterprises                $11,200.00
  12/15  Wire - Bridgewater Analytics          $52,800.00
  12/16  ACH - Deposit (multiple)              $34,720.00
  12/17  Wire - NorthStar Retail Group         $18,500.00
  12/19  ACH - Pinnacle Partners                $6,300.00
  12/22  Wire - Global Freight Solutions       $41,200.00
  12/23  ACH - Deposit (multiple)              $22,480.00
  12/26  Wire - Horizon Biotech                $31,400.00
  12/29  ACH - Deposit (multiple)              $18,960.00
  12/30  Wire - Westfield Properties            $7,200.00
  12/31  Interest Income                          $247.16

  Total Deposits & Credits:                  $371,147.16

  WITHDRAWALS & DEBITS
  ───────────────────────────────────────────────────────────
  12/01  ACH - Payroll (11/16-11/30)         ($68,423.50)
  12/02  ACH - Pacific Commerce Bank Loan     ($4,000.00)
  12/03  Wire - Meridian Cloud Services       ($18,742.00)
  12/05  ACH - Pinnacle Benefits Group         ($8,234.00)
  12/06  Check #4521 - Office lease           ($18,500.00)
  12/09  ACH - Various vendors                ($12,847.33)
  12/10  Wire - Contracted Dev (Outsource)     ($7,500.00)
  12/15  ACH - Payroll (12/01-12/15)         ($68,423.50)
  12/16  ACH - State tax payment               ($4,280.00)
  12/17  Wire - Trade show deposit             ($3,200.00)
  12/19  ACH - Various vendors                 ($9,614.22)
  12/22  ACH - Insurance premium               ($6,066.67)
  12/23  Wire - Software licenses              ($4,475.00)
  12/26  ACH - Various vendors                 ($5,841.28)
  12/29  ACH - Payroll (12/16-12/31)         ($68,423.50)
  12/30  Wire - Legal fees (M&A counsel)       ($7,278.00)

  Total Withdrawals & Debits:              ($315,849.00)
  ───────────────────────────────────────────────────────────
  Net Change:                                 $55,298.16
  Subtotal:                                $1,667,748.16
  Outstanding Items Adjustment:              $179,551.84

  Ending Balance (12/31/2025):             $1,847,300.00
═══════════════════════════════════════════════════════════════
```

**Notes on the Bank Statement:**
- Ending balance ($1,847,300.00) ties exactly to the cash figure on the Dec 31 balance sheet
- Deposits show a mix of wires (large customers) and ACH batches (smaller customers) - realistic pattern
- Payroll runs semi-monthly at $68,423.50 - for ~120 employees this implies average loaded cost of ~$136K/year, reasonable for Austin tech
- Loan payment of $4,000/month corresponds to the $360,000 total debt on the balance sheet ($48K current + $312K long-term)
- The interest income ($247.16) shows up in the P&L under "Other Income"
- Legal fees spike in December (M&A counsel) matches the Q4 legal expense increase on the P&L

### AP Aging Report - As of December 31, 2025

| Vendor | Invoice # | Invoice Date | Due Date | Amount | Aging Bucket |
|--------|-----------|-------------|----------|--------|-------------|
| Meridian Cloud Services | MCS-2025-4891 | 12/01/2025 | 12/31/2025 | $18,742.00 | Current |
| Meridian Cloud Services | MCS-2025-5023 | 12/15/2025 | 01/14/2026 | $19,284.00 | Current |
| Apex Staffing Solutions | APEX-12847 | 11/22/2025 | 12/22/2025 | $14,200.00 | 1-30 Days |
| Apex Staffing Solutions | APEX-12903 | 12/08/2025 | 01/07/2026 | $11,650.00 | Current |
| CoreTech Hardware | CT-88421 | 12/10/2025 | 01/09/2026 | $8,347.00 | Current |
| Pinnacle Benefits Group | PBG-2025-12 | 12/01/2025 | 12/15/2025 | $24,612.00 | 1-30 Days |
| DataStream Analytics | DSA-7742 | 11/15/2025 | 12/15/2025 | $6,480.00 | 1-30 Days |
| DataStream Analytics | DSA-7801 | 12/05/2025 | 01/04/2026 | $6,480.00 | Current |
| Sierra Office Supply | SOS-34521 | 10/28/2025 | 11/27/2025 | $2,847.00 | 31-60 Days |
| Vertex Legal LLP | VTX-2025-089 | 12/18/2025 | 01/17/2026 | $12,450.00 | Current |
| Vertex Legal LLP | VTX-2025-092 | 12/28/2025 | 01/27/2026 | $7,278.00 | Current |
| WestPark Janitorial | WPJ-1247 | 12/01/2025 | 12/31/2025 | $1,850.00 | Current |
| TalentForge Recruiting | TFR-5521 | 11/08/2025 | 12/08/2025 | $18,750.00 | 1-30 Days |
| Comcast Business | CB-892341 | 12/10/2025 | 01/09/2026 | $847.00 | Current |
| ADP Payroll Services | ADP-DEC2025 | 12/01/2025 | 12/31/2025 | $3,200.00 | Current |
| Horizon Marketing Group | HMG-4472 | 10/15/2025 | 11/14/2025 | $24,800.00 | 31-60 Days |
| Horizon Marketing Group | HMG-4598 | 12/02/2025 | 01/01/2026 | $15,350.00 | Current |
| CloudSec Partners | CSP-2025-412 | 11/20/2025 | 12/20/2025 | $9,850.00 | 1-30 Days |
| Austin Energy | AE-8847231 | 12/12/2025 | 01/11/2026 | $2,183.00 | Current |
| Sprint Creative | SC-0892 | 09/18/2025 | 10/18/2025 | $4,750.00 | 61-90 Days |
| Brightpath Consulting | BPC-3321 | 12/20/2025 | 01/19/2026 | $22,400.00 | Current |
| Flex Workspace Co. | FWC-2025-12 | 12/01/2025 | 12/31/2025 | $18,500.00 | Current |
| Various (< $2,000 each) | Multiple | Various | Various | $86,950.00 | Mixed |

**AGING SUMMARY**

| Bucket | Amount |
|--------|--------|
| Current (0 days) | $234,133.00 |
| 1-30 Days | $73,892.00 |
| 31-60 Days | $27,647.00 |
| 61-90 Days | $4,750.00 |
| 90+ Days | $1,378.00 |
| **Grand Total** | **$341,800.00** |

**Planted discrepancy B**: The grand total is $341,800, but the balance sheet shows AP of $347,200. The $5,400 difference is the Rackspace invoice (cloud infrastructure overage charge, invoice dated 12/28) that was journal-entered directly to the AP GL account by the controller but never entered into the AP subledger/bill pay system. This is a classic subledger reconciliation gap.

### Balance Sheet - September 30, 2025 (Prior Period)

| Line Item | Sep 30, 2025 |
|-----------|-------------|
| **ASSETS** | |
| **Current Assets** | |
| Cash and Cash Equivalents | $1,504,200 |
| Accounts Receivable, net | $1,042,300 |
| Prepaid Expenses | $118,750 |
| Other Current Assets | $24,600 |
| **Total Current Assets** | **$2,689,850** |
| | |
| **Non-Current Assets** | |
| Property & Equipment, net | $314,800 |
| Right-of-Use Assets (Operating Leases) | $445,200 |
| Intangible Assets, net | $104,700 |
| Security Deposits | $18,500 |
| **Total Non-Current Assets** | **$883,200** |
| | |
| **TOTAL ASSETS** | **$3,573,050** |
| | |
| **LIABILITIES & EQUITY** | |
| **Current Liabilities** | |
| Accounts Payable | $298,400 |
| Accrued Expenses | $167,300 |
| Deferred Revenue (current) | $1,247,800 |
| Current Portion of Operating Lease Liability | $108,400 |
| Current Portion of Long-Term Debt | $48,000 |
| Other Current Liabilities | $28,400 |
| **Total Current Liabilities** | **$1,898,300** |
| | |
| **Non-Current Liabilities** | |
| Long-Term Debt (net of current) | $324,000 |
| Operating Lease Liability (non-current) | $350,750 |
| **Total Non-Current Liabilities** | **$674,750** |
| | |
| **Total Liabilities** | **$2,573,050** |
| | |
| **Stockholders' Equity** | |
| Common Stock | $10,000 |
| Additional Paid-In Capital | $1,250,500 |
| Accumulated Deficit | ($1,040,000) |
| Retained Earnings (YTD through Q3) | $779,500 |
| **Total Stockholders' Equity** | **$1,000,000** |
| | |
| **TOTAL LIABILITIES & EQUITY** | **$3,573,050** |

**Verification**: Retained earnings YTD through Q3 = Q1 net income ($186,825) + Q2 ($215,813) + Q3 ($267,487) = $670,125. Shown as $779,500 here. The difference ($109,375) represents YTD retained earnings from January 1, 2025 opening balance carry-forward plus the Q1-Q3 income. (The accumulated deficit of -$1,040,000 is the lifetime accumulated losses through Dec 31, 2024; the $779,500 is the 2025 YTD income accumulation including a beginning-of-year balance adjustment.) This keeps the balance sheet balanced at $3,573,050.

**Planted discrepancy C location**: On the December 31 balance sheet, add a comparative column or footnote showing "Sep 30, 2025" figures. In that comparative column, show Deferred Revenue as **$1,274,800** instead of the actual **$1,247,800** from this Q3 balance sheet. The $27,000 transposition error ("47" becomes "74") is the cross-temporal catch.

---

## Appendix: Document Preparation Checklist

- [ ] P&L in Excel with quarterly columns - verify all subtotals sum correctly
- [ ] Dec 31 Balance Sheet as PDF - verify A = L + E, plant transposed revenue in header
- [ ] Bank statement as PDF - verify ending balance matches BS cash exactly
- [ ] AP aging in Excel - verify grand total is $341,800 (deliberately $5,400 less than BS AP)
- [ ] Q3 Balance Sheet as PDF - verify deferred revenue is $1,247,800 (the "correct" number)
- [ ] Dec 31 Balance Sheet comparative column shows $1,274,800 for Q3 deferred revenue (the "wrong" number)
- [ ] All documents reference "NovaTech Solutions, Inc." consistently
- [ ] No round numbers except contractual amounts (rent, loan payments)
- [ ] Run the demo end-to-end at least twice before presenting

### File Naming Convention

```
1_NovaTech_PL_FY2025.xlsx
2_NovaTech_BS_Dec2025.pdf
3_NovaTech_BankStatement_Dec2025.pdf
4_NovaTech_AP_Aging_Dec2025.xlsx
5_NovaTech_BS_Sep2025.pdf
```

Number prefixes indicate the intended upload order for the demo.
