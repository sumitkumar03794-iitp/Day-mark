"""
Flask Web Application for IPO Holding Buy & Sell Predictor.
Provides REST API endpoints and interactive web interface.
"""

from flask import Flask, render_template, request, jsonify
from ipo_engine import (
    IPOInput,
    IPOPredictor,
    IPOResult,
    PRESET_IPOS,
    IPOPortfolio,
)
from dataclasses import asdict

app = Flask(__name__)

# In-memory user portfolio for demo/session use
session_portfolio = IPOPortfolio()
# Preload with 2 real-world benchmarks for immediate rich experience
session_portfolio.add_holding(PRESET_IPOS["premier_energies"])
session_portfolio.add_holding(PRESET_IPOS["tata_tech"])


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/presets", methods=["GET"])
def get_presets():
    """Return list of available preset IPO benchmark data."""
    data = {}
    for key, ipo in PRESET_IPOS.items():
        data[key] = asdict(ipo)
    return jsonify({"status": "success", "presets": data})


@app.route("/api/predict", methods=["POST"])
def predict():
    """Run prediction on user-submitted IPO parameters."""
    try:
        req = request.get_json(force=True)

        ipo = IPOInput(
            company_name=str(req.get("company_name", "Custom IPO")).strip(),
            symbol=str(req.get("symbol", "IPO")).strip().upper(),
            sector=str(req.get("sector", "General")).strip(),
            issue_price=float(req.get("issue_price", 100)),
            current_price=float(req.get("current_price", 100)),
            gmp=float(req.get("gmp", 0)),
            lot_size=int(req.get("lot_size", 1)),
            lots_allotted=int(req.get("lots_allotted", 1)),
            qib_subscription=float(req.get("qib_subscription", 1.0)),
            nii_subscription=float(req.get("nii_subscription", 1.0)),
            retail_subscription=float(req.get("retail_subscription", 1.0)),
            total_subscription=float(req.get("total_subscription", 1.0)),
            fresh_issue_pct=float(req.get("fresh_issue_pct", 50.0)),
            promoter_holding_post=float(req.get("promoter_holding_post", 50.0)),
            revenue_cagr_3yr=float(req.get("revenue_cagr_3yr", 15.0)),
            pat_margin=float(req.get("pat_margin", 10.0)),
            roce=float(req.get("roce", 15.0)),
            debt_to_equity=float(req.get("debt_to_equity", 0.5)),
            pe_ratio=float(req.get("pe_ratio", 25.0)),
            industry_pe=float(req.get("industry_pe", 25.0)),
            listing_date=req.get("listing_date") or None,
            investor_horizon=str(req.get("investor_horizon", "medium_term")),
            market_sentiment=str(req.get("market_sentiment", "neutral")),
        )

        predictor = IPOPredictor(ipo)
        result = predictor.evaluate()

        return jsonify({
            "status": "success",
            "data": asdict(result),
            "input": asdict(ipo),
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/api/portfolio", methods=["GET"])
def get_portfolio():
    """Get evaluated portfolio statistics."""
    summary = session_portfolio.evaluate_portfolio()
    # Serialize items
    items_serialized = [asdict(item) for item in summary["items"]]
    summary["items"] = items_serialized
    return jsonify({"status": "success", "portfolio": summary})


@app.route("/api/portfolio/add", methods=["POST"])
def add_to_portfolio():
    """Add a new IPO to user portfolio."""
    try:
        req = request.get_json(force=True)
        ipo = IPOInput(
            company_name=str(req.get("company_name", "Custom IPO")).strip(),
            symbol=str(req.get("symbol", "IPO")).strip().upper(),
            sector=str(req.get("sector", "General")).strip(),
            issue_price=float(req.get("issue_price", 100)),
            current_price=float(req.get("current_price", 100)),
            gmp=float(req.get("gmp", 0)),
            lot_size=int(req.get("lot_size", 1)),
            lots_allotted=int(req.get("lots_allotted", 1)),
            qib_subscription=float(req.get("qib_subscription", 1.0)),
            nii_subscription=float(req.get("nii_subscription", 1.0)),
            retail_subscription=float(req.get("retail_subscription", 1.0)),
            total_subscription=float(req.get("total_subscription", 1.0)),
            fresh_issue_pct=float(req.get("fresh_issue_pct", 50.0)),
            promoter_holding_post=float(req.get("promoter_holding_post", 50.0)),
            revenue_cagr_3yr=float(req.get("revenue_cagr_3yr", 15.0)),
            pat_margin=float(req.get("pat_margin", 10.0)),
            roce=float(req.get("roce", 15.0)),
            debt_to_equity=float(req.get("debt_to_equity", 0.5)),
            pe_ratio=float(req.get("pe_ratio", 25.0)),
            industry_pe=float(req.get("industry_pe", 25.0)),
            listing_date=req.get("listing_date") or None,
            investor_horizon=str(req.get("investor_horizon", "medium_term")),
            market_sentiment=str(req.get("market_sentiment", "neutral")),
        )
        session_portfolio.add_holding(ipo)
        return jsonify({"status": "success", "message": f"Added {ipo.symbol} to portfolio."})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400


@app.route("/api/portfolio/clear", methods=["POST"])
def clear_portfolio():
    session_portfolio.clear()
    return jsonify({"status": "success", "message": "Portfolio cleared."})


if __name__ == "__main__":
    print("Starting IPO Holding Predictor Web App on http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=False)
