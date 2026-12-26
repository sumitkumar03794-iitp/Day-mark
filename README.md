# 📈 IPO Holding Buy & Sell Predictor

An institutional-grade algorithmic decision engine designed for investors allotted IPO shares, pre-IPO holders, and post-listing swing traders.

The tool quantitatively scores IPOs across 5 core pillars (Valuation, Institutional Demand, Sentiment/GMP, Issue Structure, and Financials) to output actionable **Buy, Hold, Partial Profit Booking, or Stop-Loss Exit** recommendations with dynamic trailing stops, price targets, and anchor lock-in countdown alerts.

---

## 🚀 Key Features

1. **5-Pillar Quantitative Scoring Engine (0 to 100)**:
   - **Valuation (20 pts)**: IPO P/E relative to industry peer multiples, earnings quality.
   - **Institutional Demand (25 pts)**: QIB subscription multiple (weight: 12 pts), NII/HNI leverage (7 pts), and Retail/Total demand (6 pts).
   - **Grey Market Premium & Sentiment (20 pts)**: Expected listing premium percentage and broader market trend.
   - **Issue Quality & Structure (15 pts)**: Fresh Issue vs OFS percentage (penalizes >80% OFS exit-pumps), post-issue promoter skin-in-the-game.
   - **Financial Fundamentals (20 pts)**: 3-Year Revenue CAGR, PAT Margins, ROCE, and Debt-to-Equity safety.

2. **Actionable Decision Output**:
   - `STRONG BUY / ACCUMULATE`: High fundamental quality with attractive risk-reward.
   - `HOLD (TRAIL STOP-LOSS)`: Healthy momentum backed by institutional demand; protects downside.
   - `PARTIAL PROFIT (BOOK 50%, TRAIL 50%)`: Euphoric pop with stretched valuation; de-risks principal while letting house money ride.
   - `STOP-LOSS HIT / EXIT IMMEDIATELY`: Weak institutional interest, discount listing, or structural red flags.

3. **Dynamic Risk Management**:
   - Automated trailing stop-loss (₹ and % risk from CMP).
   - Near-term Target 1 and Growth Target 2 with Risk-to-Reward ratio.
   - Unrealized P&L calculator.

4. **Anchor Investor Lock-In Calendar**:
   - Tracks **30-Day Lock-in** (50% of institutional anchor shares unlock).
   - Tracks **90-Day Lock-in** (remaining 50% anchor shares unlock).
   - Flags imminent supply dumps and alerts you when to tighten stop-losses.

5. **Multi-Horizon Strategy Customizer**:
   - **Listing Day Flipper**: 9:45 AM - 10:15 AM execution steps, VWAP rules.
   - **Short-Term (1-4 Weeks)**: Momentum swings and early post-listing base formations.
   - **Medium-Term (1-6 Months)**: Navigating anchor unlock supply & first audited quarter results.
   - **Long-Term Compounder (1-3+ Years)**: Multi-year business moat and ROCE compounding.

6. **Interactive What-If Scenario Slider**:
   - Real-time price slider to simulate price fluctuations and observe live stop-loss adjustments.

7. **Consolidated Portfolio Basket**:
   - Track multiple allotted IPOs concurrently with aggregated P&L and urgent exit notifications.

---

## 🛠️ Quick Start

### 1. Launch Interactive Web Dashboard
Run the web application:
```bash
python run_predictor.py
# Or:
python app.py
```
Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser.

### 2. Command Line Interface (CLI)
Evaluate benchmarks or custom IPOs right inside your terminal:

```bash
# Evaluate a benchmark preset (e.g. Premier Energies, Tata Tech, Paytm)
python ipo_cli.py --preset premier_energies
python ipo_cli.py --preset tata_tech
python ipo_cli.py --preset paytm_caution

# Run interactive terminal step-by-step wizard
python ipo_cli.py --interactive

# Evaluate multi-holding portfolio basket
python ipo_cli.py --portfolio

# List all available presets
python ipo_cli.py --list-presets
```

---

## 📊 Pre-Loaded Real-World Benchmark Cases

- **Premier Energies Ltd (`PREMIERENE`)**: Massive QIB (216x), solar capex fresh issue, multi-bagger momentum -> `HOLD (TRAIL STOP-LOSS)`.
- **Tata Technologies Ltd (`TATATECH`)**: 100% OFS, 203x QIB, +140% listing pop -> `PARTIAL PROFIT (BOOK 50%) / OFS FLIP`.
- **Bajaj Housing Finance (`BAJAJHFL`)**: High demand NBFC, stellar parentage -> `PARTIAL PROFIT / HOLD CORE`.
- **One97 Communications / Paytm (`PAYTM`)**: Loss-making, low QIB (2.79x), discount listing -> `STOP-LOSS HIT / EXIT IMMEDIATELY`.
- **Zomato Ltd (`ZOMATO`)**: Fresh capital for quick commerce growth, turnaround earnings -> `ACCUMULATE ON DIP / LONG-TERM COMPOUNDER`.
- **Ola Electric (`OLAELEC`)**: High buzz EV player, monitor 30-day anchor lock-in supply -> `SHORT-TERM PROFIT BOOK / CAUTION`.

---

## 📁 Project Structure

```
.
├── ipo_engine/
│   ├── __init__.py          # Package exports
│   ├── core.py              # Quantitative scoring, horizon matrices & risk engine
│   ├── presets.py           # Real-world benchmark IPO datasets
│   └── portfolio.py         # Multi-holding portfolio evaluation
├── app.py                   # Flask Web Server & REST API
├── run_predictor.py         # One-click browser & server launcher
├── ipo_cli.py               # Interactive CLI wizard & terminal tool
├── templates/
│   └── index.html           # Dark-mode dashboard (Tailwind, Lucide, Chart.js)
├── static/
│   ├── css/style.css        # Glassmorphism styling and custom themes
│   └── js/main.js           # Client-side reactivity, chart & scenario slider
└── README.md
```
