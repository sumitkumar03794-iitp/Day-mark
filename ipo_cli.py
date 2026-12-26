"""
Command Line Interface (CLI) for IPO Holding Buy/Sell Predictor.
Allows running predictions from terminal interactively or with presets.
"""

import sys
import argparse
from ipo_engine import IPOInput, IPOPredictor, PRESET_IPOS, IPOPortfolio

# Ensure utf-8 output in Windows terminals
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass


def format_currency(val: float) -> str:
    try:
        return f"₹{val:,.2f}"
    except Exception:
        return f"Rs. {val:,.2f}"



def print_prediction(res):
    print("=" * 75)
    print(f" IPO HOLDING PREDICTION & STRATEGY REPORT: {res.company_name} ({res.symbol})")
    print("=" * 75)
    print(f" Sector:            {res.sector}")
    print(f" Overall Rating:    {res.score.total_score}/100 (Grade: {res.score.grade})")
    print(f" Primary Verdict:   >>> {res.overall_verdict} <<<")
    print(f" Confidence:        {res.confidence_level}")
    print("-" * 75)
    print(" PRICE LEVELS & RISK MANAGEMENT:")
    print(f"   Issue Price:        {format_currency(res.levels.issue_price)}")
    print(f"   Current Price (CMP):{format_currency(res.levels.current_price)} ({res.levels.gain_pct:+.2f}%)")
    print(f"   Unrealized P&L:     {format_currency(res.levels.unrealized_pnl)}")
    print(f"   Trailing Stop-Loss: {format_currency(res.levels.suggested_stop_loss)} ({res.levels.stop_loss_pct:+.1f}%)")
    print(f"   Target 1 (Near):    {format_currency(res.levels.target_1)} (+{res.levels.target_1_pct:.1f}%)")
    print(f"   Target 2 (Growth):  {format_currency(res.levels.target_2)} (+{res.levels.target_2_pct:.1f}%)")
    print(f"   Risk / Reward:      1 : {res.levels.risk_reward_ratio}")
    print("-" * 75)
    print(" SCORE BREAKDOWN:")
    print(f"   • Valuation:        {res.score.valuation_score:4.1f} / 20.0")
    print(f"   • Demand / QIB:     {res.score.demand_score:4.1f} / 25.0")
    print(f"   • GMP / Sentiment:  {res.score.sentiment_gmp_score:4.1f} / 20.0")
    print(f"   • Issue Quality:    {res.score.issue_structure_score:4.1f} / 15.0")
    print(f"   • Fundamentals:     {res.score.fundamentals_score:4.1f} / 20.0")
    print("-" * 75)
    print(" ANCHOR INVESTOR LOCK-IN TIMELINE:")
    print(f"   • 30-Day Lock-in:   {res.anchor_lockin.day_30_status} (Date: {res.anchor_lockin.day_30_date})")
    print(f"   • 90-Day Lock-in:   {res.anchor_lockin.day_90_status} (Date: {res.anchor_lockin.day_90_date})")
    print(f"   • Lock-in Risk:     {res.anchor_lockin.lockin_risk_level.upper()}")
    print(f"   • Note:             {res.anchor_lockin.lockin_advice}")
    print("-" * 75)
    print(" KEY CATALYSTS & STRENGTHS:")
    for s in res.key_strengths:
        print(f"   [+] {s}")
    print("\n RISK FACTORS & WARNING FLAGS:")
    for r in res.risk_factors:
        print(f"   [-] {r}")
    print("-" * 75)
    print(" ACTIONABLE EXECUTION PLAN:")
    advice = res.horizon_advice.get("medium_term")
    if advice:
        print(f"   Summary: {advice.summary}")
        for step in advice.execution_plan:
            print(f"   -> {step}")
    print("=" * 75)


def run_interactive():
    print("\n=== IPO Holding Prediction Wizard ===")
    company_name = input("Company Name [e.g. Acme Tech Ltd]: ").strip() or "Acme Tech Ltd"
    symbol = input("Stock Symbol [e.g. ACMETECH]: ").strip() or "ACMETECH"
    sector = input("Sector [e.g. Information Technology]: ").strip() or "General"

    issue_price = float(input("Issue Price (₹) [e.g. 500]: ").strip() or 500)
    current_price = float(input("Current Market Price (₹) [e.g. 620]: ").strip() or 620)
    gmp = float(input("Grey Market Premium (GMP ₹) [e.g. 100]: ").strip() or 0)
    lot_size = int(input("Lot Size (Shares per lot) [e.g. 30]: ").strip() or 1)
    lots_allotted = int(input("Lots Allotted [e.g. 1]: ").strip() or 1)

    print("\n-- Subscription Figures (x times) --")
    qib = float(input("QIB Subscription [e.g. 35.0]: ").strip() or 1.0)
    nii = float(input("NII/HNI Subscription [e.g. 20.0]: ").strip() or 1.0)
    retail = float(input("Retail Subscription [e.g. 10.0]: ").strip() or 1.0)
    total_sub = float(input("Total Subscription [e.g. 25.0]: ").strip() or 1.0)

    print("\n-- Issue Structure & Fundamentals --")
    fresh_pct = float(input("Fresh Issue % [0-100, e.g. 60]: ").strip() or 50)
    rev_growth = float(input("3-Yr Revenue CAGR % [e.g. 20]: ").strip() or 15)
    pat_margin = float(input("PAT Margin % [e.g. 12]: ").strip() or 8)
    roce = float(input("ROCE % [e.g. 18]: ").strip() or 14)
    de = float(input("Debt to Equity [e.g. 0.4]: ").strip() or 0.5)
    pe = float(input("P/E Ratio [e.g. 30]: ").strip() or 25)
    ind_pe = float(input("Industry Peer Average P/E [e.g. 28]: ").strip() or 25)

    listing_date = input("Listing Date (YYYY-MM-DD) [or leave blank]: ").strip() or None
    horizon = input("Investor Horizon (listing_day/short_term/medium_term/long_term) [default: medium_term]: ").strip() or "medium_term"

    ipo_data = IPOInput(
        company_name=company_name,
        symbol=symbol,
        sector=sector,
        issue_price=issue_price,
        current_price=current_price,
        gmp=gmp,
        lot_size=lot_size,
        lots_allotted=lots_allotted,
        qib_subscription=qib,
        nii_subscription=nii,
        retail_subscription=retail,
        total_subscription=total_sub,
        fresh_issue_pct=fresh_pct,
        revenue_cagr_3yr=rev_growth,
        pat_margin=pat_margin,
        roce=roce,
        debt_to_equity=de,
        pe_ratio=pe,
        industry_pe=ind_pe,
        listing_date=listing_date,
        investor_horizon=horizon,
    )

    pred = IPOPredictor(ipo_data)
    res = pred.evaluate()
    print_prediction(res)


def main():
    parser = argparse.ArgumentParser(description="Predict Buy/Hold/Sell/Exit on IPO Holdings")
    parser.add_argument("--preset", type=str, choices=list(PRESET_IPOS.keys()), help="Evaluate a pre-configured benchmark IPO")
    parser.add_argument("--list-presets", action="store_true", help="List available preset IPOs")
    parser.add_argument("--interactive", action="store_true", help="Run interactive terminal wizard")
    parser.add_argument("--portfolio", action="store_true", help="Evaluate demo basket of IPOs")

    args = parser.parse_args()

    if args.list_presets:
        print("\nAvailable Benchmark Presets:")
        for k, v in PRESET_IPOS.items():
            print(f"  • {k:18} : {v.company_name} ({v.symbol}) - Issue: ₹{v.issue_price}")
        return

    if args.portfolio:
        portfolio = IPOPortfolio()
        for p in ["tata_tech", "premier_energies", "bajaj_housing"]:
            portfolio.add_holding(PRESET_IPOS[p])
        data = portfolio.evaluate_portfolio()
        print("\n" + "=" * 60)
        print("  CONSOLIDATED IPO HOLDINGS PORTFOLIO EVALUATION")
        print("=" * 60)
        print(f" Holdings Count:     {data['total_holdings_count']}")
        print(f" Capital Invested:   {format_currency(data['total_capital_invested'])}")
        print(f" Current Value:      {format_currency(data['total_current_value'])}")
        print(f" Total Net P&L:      {format_currency(data['total_unrealized_pnl'])} ({data['total_pnl_pct']:+.2f}%)")
        print("\n Urgent Actions Required:")
        for act in data["urgent_actions"]:
            print(f"  [!] {act}")
        print("\n Anchor Lock-in Alerts:")
        for al in data["anchor_alerts"]:
            print(f"  [*] {al}")
        print("=" * 60)
        return

    if args.preset:
        ipo = PRESET_IPOS[args.preset]
        pred = IPOPredictor(ipo)
        res = pred.evaluate()
        print_prediction(res)
        return

    if args.interactive or len(sys.argv) == 1:
        run_interactive()


if __name__ == "__main__":
    main()
