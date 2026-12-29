import csv
import os
from datetime import datetime

OUTPUT_FILE = "portfolio_summary.csv"

# Sample prices used when live prices are not available (offline fallback)
SAMPLE_PRICES = {
    "AAPL": 195.50, "MSFT": 410.20, "GOOGL": 172.30, "AMZN": 185.10,
    "TSLA": 248.75, "META": 485.60, "NVDA": 880.40, "NFLX": 610.00,
    "JPM": 198.30, "KO": 61.20,
}


def get_current_price(ticker):
    """Try live price (yfinance), then sample prices, then ask the user."""
    try:
        import yfinance as yf  # optional: pip install yfinance
        price = yf.Ticker(ticker).fast_info["last_price"]
        if price:
            return float(price), "live"
    except Exception:
        pass

    if ticker in SAMPLE_PRICES:
        return SAMPLE_PRICES[ticker], "sample"

    while True:
        try:
            return float(input(f"  Enter current price for {ticker}: ")), "manual"
        except ValueError:
            print("  Please enter a valid number.")


def read_positive_float(prompt):
    while True:
        try:
            value = float(input(prompt))
            if value > 0:
                return value
            print("  Value must be greater than 0.")
        except ValueError:
            print("  Please enter a valid number.")


def read_positive_int(prompt):
    while True:
        try:
            value = int(input(prompt))
            if value > 0:
                return value
            print("  Value must be greater than 0.")
        except ValueError:
            print("  Please enter a whole number.")


def add_positions(portfolio):
    """Collect holdings from the user into a dictionary."""
    print("\nEnter your holdings (type 'done' as ticker to finish).")
    while True:
        ticker = input("\nTicker symbol: ").strip().upper()
        if ticker == "DONE":
            break
        if not ticker.isalpha():
            print("  Invalid ticker. Use letters only (e.g. AAPL).")
            continue
        buy_price = read_positive_float("  Buy price: ")
        quantity = read_positive_int("  Quantity: ")

        if ticker in portfolio:  # merge with existing holding (average price)
            old = portfolio[ticker]
            total_qty = old["quantity"] + quantity
            avg = (old["buy_price"] * old["quantity"] + buy_price * quantity) / total_qty
            portfolio[ticker] = {"buy_price": avg, "quantity": total_qty}
        else:
            portfolio[ticker] = {"buy_price": buy_price, "quantity": quantity}
    return portfolio


def analyze(portfolio):
    """Return a list of rows with invested, current value and gain/loss."""
    rows = []
    for ticker, pos in portfolio.items():
        current, source = get_current_price(ticker)
        invested = pos["buy_price"] * pos["quantity"]
        value = current * pos["quantity"]
        gain = value - invested
        pct = gain / invested * 100
        rows.append({
            "ticker": ticker,
            "quantity": pos["quantity"],
            "buy_price": pos["buy_price"],
            "current_price": current,
            "invested": invested,
            "current_value": value,
            "gain_loss": gain,
            "gain_loss_pct": pct,
            "price_source": source,
        })
    return rows


def print_report(rows):
    print("\n" + "=" * 86)
    print(f"{'Ticker':<8}{'Qty':>6}{'Buy':>10}{'Current':>10}{'Invested':>13}{'Value':>13}{'Gain/Loss':>12}{'%':>9}")
    print("-" * 86)
    for r in rows:
        print(f"{r['ticker']:<8}{r['quantity']:>6}{r['buy_price']:>10.2f}{r['current_price']:>10.2f}"
              f"{r['invested']:>13.2f}{r['current_value']:>13.2f}{r['gain_loss']:>12.2f}{r['gain_loss_pct']:>8.2f}%")
    print("-" * 86)

    total_inv = sum(r["invested"] for r in rows)
    total_val = sum(r["current_value"] for r in rows)
    total_gain = total_val - total_inv
    total_pct = total_gain / total_inv * 100 if total_inv else 0
    print(f"Total invested : {total_inv:,.2f}")
    print(f"Portfolio value: {total_val:,.2f}")
    print(f"Total gain/loss: {total_gain:,.2f} ({total_pct:.2f}%)")
    print("=" * 86)
    return total_inv, total_val, total_gain, total_pct


def save_csv(rows, totals, filename=OUTPUT_FILE):
    """Write the transaction summary to CSV (appends a timestamped log)."""
    file_exists = os.path.isfile(filename)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    fields = ["timestamp", "ticker", "quantity", "buy_price", "current_price",
              "invested", "current_value", "gain_loss", "gain_loss_pct", "price_source"]
    with open(filename, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not file_exists:
            writer.writeheader()
        for r in rows:
            row = {k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}
            row["timestamp"] = timestamp
            writer.writerow(row)
        total_inv, total_val, total_gain, total_pct = totals
        writer.writerow({
            "timestamp": timestamp, "ticker": "TOTAL",
            "invested": round(total_inv, 2), "current_value": round(total_val, 2),
            "gain_loss": round(total_gain, 2), "gain_loss_pct": round(total_pct, 2),
        })
    print(f"\nSaved summary to {filename}")


def main():
    print("=== STOCK PORTFOLIO PERFORMANCE TRACKER ===")
    portfolio = add_positions({})
    if not portfolio:
        print("No holdings entered. Goodbye!")
        return
    rows = analyze(portfolio)
    totals = print_report(rows)
    save_csv(rows, totals)


if __name__ == "__main__":
    main()
