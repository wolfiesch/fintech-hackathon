"""
Pre-cached agent responses for the 4 demo documents.

These are used when:
1. Claude API is unavailable (no credits, no internet)
2. Demo rehearsal mode (instant responses, no API latency)

The responses mirror exactly what the agent would produce,
with the 3 planted discrepancies correctly identified.
"""

CACHED_RESPONSES: dict[str, dict] = {
    "Income Statement (P&L)": {
        "document_type": "income_statement",
        "company_name": "Acme SaaS Corp",
        "period": "FY2025",
        "extracted_entities": {
            "total_revenue": {
                "label": "Total Revenue",
                "value": 4200000.0,
                "context": "Sum of Subscription Revenue ($3,570,000) + Professional Services ($420,000) + Setup & Onboarding ($210,000)"
            },
            "subscription_revenue": {
                "label": "Subscription Revenue",
                "value": 3570000.0,
                "context": "Primary SaaS recurring revenue line"
            },
            "professional_services_revenue": {
                "label": "Professional Services",
                "value": 420000.0,
                "context": "Services revenue"
            },
            "total_cogs": {
                "label": "Total COGS",
                "value": 2100000.0,
                "context": "AWS + Support + Licenses + Payment Processing"
            },
            "gross_profit": {
                "label": "Gross Profit",
                "value": 2100000.0,
                "context": "Revenue ($4.2M) minus COGS ($2.1M) = 50% gross margin"
            },
            "total_operating_expenses": {
                "label": "Total Operating Expenses",
                "value": 1680000.0,
                "context": "S&M + R&D + G&A + D&A"
            },
            "operating_income": {
                "label": "Operating Income (EBIT)",
                "value": 420000.0,
                "context": "Gross Profit minus OpEx"
            },
            "income_before_tax": {
                "label": "Income Before Tax",
                "value": 400000.0,
                "context": "EBIT plus interest/other"
            },
            "net_income": {
                "label": "Net Income",
                "value": 380000.0,
                "context": "Bottom line after 5% tax"
            }
        },
        "cross_references": [],
        "findings": [],
        "narrative": "First document processed. Acme SaaS Corp generated $4.2M in revenue for FY2025 with a 50% gross margin and $380K net income. Recording all P&L line items as the financial baseline for cross-document verification."
    },

    "Balance Sheet": {
        "document_type": "balance_sheet",
        "company_name": "Acme SaaS Corp",
        "period": "FY2025",
        "extracted_entities": {
            "cash_and_equivalents": {
                "label": "Cash and Cash Equivalents",
                "value": 1200000.0,
                "context": "Current asset - primary liquidity"
            },
            "accounts_receivable": {
                "label": "Accounts Receivable",
                "value": 450000.0,
                "context": "Current asset - outstanding customer invoices"
            },
            "total_current_assets": {
                "label": "Total Current Assets",
                "value": 1765000.0,
                "context": "Cash + AR + Prepaid + Other"
            },
            "total_assets": {
                "label": "Total Assets",
                "value": 2180000.0,
                "context": "Current ($1,765K) + Non-Current ($415K)"
            },
            "accounts_payable": {
                "label": "Accounts Payable",
                "value": 200000.0,
                "context": "Current liability - outstanding vendor invoices"
            },
            "deferred_revenue": {
                "label": "Deferred Revenue",
                "value": 320000.0,
                "context": "Prepaid subscriptions not yet recognized"
            },
            "total_current_liabilities": {
                "label": "Total Current Liabilities",
                "value": 750000.0,
                "context": "AP + Accrued + Deferred Rev + Current Debt"
            },
            "total_liabilities": {
                "label": "Total Liabilities",
                "value": 950000.0,
                "context": "Current ($750K) + Non-Current ($200K)"
            },
            "retained_earnings": {
                "label": "Retained Earnings",
                "value": 380000.0,
                "context": "Accumulated earnings"
            },
            "total_equity": {
                "label": "Total Stockholders' Equity",
                "value": 1230000.0,
                "context": "Common Stock + APIC + Retained Earnings"
            },
            "total_liabilities_and_equity": {
                "label": "Total Liabilities & Equity",
                "value": 2180000.0,
                "context": "Must equal Total Assets"
            }
        },
        "cross_references": [
            {
                "from_entity": "retained_earnings",
                "from_document": "Balance Sheet",
                "to_entity": "net_income",
                "to_document": "Income Statement (P&L)",
                "status": "consistent",
                "delta": 0.0,
                "explanation": "Retained Earnings of $380,000 on the balance sheet matches Net Income of $380,000 from the P&L. This is consistent for a first-year company (no prior retained earnings). The earnings flow-through ties out."
            }
        ],
        "findings": [
            {
                "type": "observation",
                "severity": "low",
                "title": "Retained earnings ties to net income",
                "description": "Retained Earnings ($380,000) equals Net Income ($380,000) from the Income Statement, consistent with a first full fiscal year. The P&L-to-BS earnings bridge is clean.",
                "documents": ["Income Statement (P&L)", "Balance Sheet"],
                "entities": ["retained_earnings", "net_income"],
                "amount": 0.0
            }
        ],
        "narrative": "Balance sheet ties to the income statement. Retained earnings movement of $380,000 matches net income exactly - the P&L-to-BS bridge is consistent. Total assets equal total liabilities & equity at $2.18M. Recording all balance sheet entities for cross-document verification."
    },

    "Bank Statements": {
        "document_type": "bank_statement",
        "company_name": "Acme SaaS Corp",
        "period": "FY2025",
        "extracted_entities": {
            "total_bank_deposits": {
                "label": "Total Bank Deposits",
                "value": 3800000.0,
                "context": "Sum of all monthly deposits (Jan-Dec 2025)"
            },
            "total_bank_withdrawals": {
                "label": "Total Bank Withdrawals",
                "value": 3760000.0,
                "context": "Sum of all monthly withdrawals"
            },
            "opening_balance": {
                "label": "Opening Balance",
                "value": 1000000.0,
                "context": "Balance as of January 1, 2025"
            },
            "closing_balance": {
                "label": "Closing Balance",
                "value": 1040000.0,
                "context": "Balance as of December 31, 2025 (should reconcile to BS cash)"
            }
        },
        "cross_references": [
            {
                "from_entity": "total_bank_deposits",
                "from_document": "Bank Statements",
                "to_entity": "total_revenue",
                "to_document": "Income Statement (P&L)",
                "status": "discrepancy",
                "delta": 400000.0,
                "explanation": "Total bank deposits ($3,800,000) are $400,000 LESS than reported revenue ($4,200,000). While some timing difference is normal (e.g., AR collections lag), a $400K gap (9.5% of revenue) is material and warrants investigation. Possible causes: (1) revenue recognized but not yet collected, (2) related-party transactions not flowing through the bank, (3) channel stuffing with extended terms, or (4) fictitious revenue."
            },
            {
                "from_entity": "closing_balance",
                "from_document": "Bank Statements",
                "to_entity": "cash_and_equivalents",
                "to_document": "Balance Sheet",
                "status": "discrepancy",
                "delta": 160000.0,
                "explanation": "Bank closing balance ($1,040,000) differs from BS cash ($1,200,000) by $160,000. This could indicate additional cash accounts, petty cash, or other cash equivalents not reflected in this bank account."
            }
        ],
        "findings": [
            {
                "type": "discrepancy",
                "severity": "high",
                "title": "Revenue-to-cash gap: $400K unaccounted",
                "description": "P&L reports Total Revenue of $4,200,000 but total bank deposits for FY2025 are only $3,800,000 - a $400,000 gap (9.5% of revenue). This is a material discrepancy. In a QoE context, this raises questions about revenue quality. The gap could indicate: (1) $400K in AR not yet collected (but AR is only $450K, so most AR would need to be from recent revenue), (2) revenue recognized on extended terms, (3) related-party revenue not flowing through operating accounts, or (4) potentially overstated revenue. Recommend requesting AR aging and revenue detail by customer to investigate.",
                "documents": ["Income Statement (P&L)", "Bank Statements"],
                "entities": ["total_revenue", "total_bank_deposits"],
                "amount": 400000.0
            }
        ],
        "narrative": "WARNING: $400,000 gap between reported revenue ($4.2M) and bank deposits ($3.8M). This is a 9.5% discrepancy - material for a QoE engagement. The gap could indicate uncollected receivables, related-party transactions, or overstated revenue. Additionally, the bank closing balance ($1.04M) doesn't fully reconcile to the BS cash position ($1.2M), suggesting additional cash accounts."
    },

    "AP Aging Report": {
        "document_type": "ap_aging",
        "company_name": "Acme SaaS Corp",
        "period": "FY2025",
        "extracted_entities": {
            "ap_aging_total": {
                "label": "Total Outstanding AP (per Aging)",
                "value": 350000.0,
                "context": "Sum of all vendor balances across all aging buckets"
            },
            "ap_current": {
                "label": "AP Current (not yet due)",
                "value": 139000.0,
                "context": "Invoices not yet past due"
            },
            "ap_1_30_days": {
                "label": "AP 1-30 Days Past Due",
                "value": 53000.0,
                "context": "Recently overdue invoices"
            },
            "ap_31_60_days": {
                "label": "AP 31-60 Days Past Due",
                "value": 39000.0,
                "context": "Moderately overdue invoices"
            },
            "ap_61_90_days": {
                "label": "AP 61-90 Days Past Due",
                "value": 24000.0,
                "context": "Significantly overdue invoices"
            },
            "ap_90_plus_days": {
                "label": "AP 90+ Days Past Due",
                "value": 95000.0,
                "context": "Severely overdue invoices - 27% of total AP"
            }
        },
        "cross_references": [
            {
                "from_entity": "ap_aging_total",
                "from_document": "AP Aging Report",
                "to_entity": "accounts_payable",
                "to_document": "Balance Sheet",
                "status": "discrepancy",
                "delta": 150000.0,
                "explanation": "The AP aging report totals $350,000 in outstanding payables, but the balance sheet reports only $200,000 in Accounts Payable. This $150,000 gap (75% understatement) means there are $150K in vendor obligations NOT recorded on the balance sheet. This is a material understatement of liabilities that directly impacts reported equity and financial ratios."
            }
        ],
        "findings": [
            {
                "type": "discrepancy",
                "severity": "high",
                "title": "Unrecorded liabilities: $150K AP understatement",
                "description": "The AP aging report shows $350,000 in total outstanding payables, but the balance sheet reports only $200,000 in Accounts Payable. There are $150,000 in vendor obligations not recorded on the balance sheet. This is a 75% understatement of AP. The unrecorded liabilities would reduce reported equity by $150K and worsen the current ratio from 2.35x to 1.96x. This is a classic QoE adjustment - the target's net working capital is overstated.",
                "documents": ["Balance Sheet", "AP Aging Report"],
                "entities": ["accounts_payable", "ap_aging_total"],
                "amount": 150000.0
            },
            {
                "type": "risk",
                "severity": "high",
                "title": "Severe AP aging concentration: 27% past 90 days",
                "description": "$95,000 of the $350,000 total AP (27%) is more than 90 days past due. This concentration in the oldest aging bucket is a liquidity stress indicator. Major overdue vendors include Salesforce ($25K), Acme Legal ($20K), AWS ($15K), HubSpot ($15K), and WeWork ($10K). When a company can't pay its cloud infrastructure and legal providers on time, it signals cash flow problems that go beyond simple administrative delays.",
                "documents": ["AP Aging Report"],
                "entities": ["ap_90_plus_days", "ap_aging_total"],
                "amount": 95000.0
            }
        ],
        "narrative": "Two critical findings from the AP aging report. First, $150,000 in payables are NOT on the balance sheet - the BS shows AP of $200K but the aging totals $350K. This is a material understatement of liabilities. Second, 27% of all payables ($95K) are more than 90 days overdue, with major vendors like AWS and Salesforce unpaid. This combination - hidden liabilities plus inability to pay existing vendors - is a significant going concern indicator that would be a key finding in any QoE report."
    }
}
