"""
Simple VaR and ES Predictor
Asks for a ticker, downloads price history from Yahoo Finance,
and calculates 1-day Value at Risk (VaR) and Expected Shortfall (ES).

Run:  python var_es_predictor.py
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
from scipy.stats import norm


def fetch_close(ticker, period="10y"):
    """Download Close prices. Returns empty Series if ticker is invalid."""
    df = yf.Ticker(ticker).history(period=period, auto_adjust=True)
    if df.empty:
        return pd.Series(dtype=float)
    # history() can return a MultiIndex column in newer yfinance
    if isinstance(df.columns, pd.MultiIndex):
        close = df["Close"][ticker] if ticker in df["Close"].columns else df["Close"].iloc[:, 0]
    else:
        close = df["Close"]
    return close.dropna()


def get_ticker():
    ticker = input("Enter ticker (e.g. TCS.NS, RELIANCE.NS, AAPL, ^NSEI, ^GSPC): ").strip().upper()
    if not ticker:
        ticker = "TCS.NS"
        print(f"No ticker entered, using {ticker}")
    return ticker


def main():
    # 1. User inputs
    ticker = get_ticker()

    try:
        investment = float(input("Enter investment amount [100000]: ") or 100000)
    except ValueError:
        investment = 100000
        print("Invalid amount, using 100000")

    try:
        conf_input = input("Enter confidence level % [95]: ") or "95"
        confidence = float(conf_input) / 100
    except ValueError:
        confidence = 0.95
        print("Invalid confidence, using 95%")

    alpha = 1 - confidence  # tail probability, e.g. 0.05 for 95%

    # 2. Download data
    close = fetch_close(ticker, period="10y")

    # Helpful fallback: TCS -> TCS.NS for Indian stocks
    if close.empty and "." not in ticker and not ticker.startswith("^"):
        alt = ticker + ".NS"
        print(f"No data for {ticker}, trying {alt} (NSE)...")
        close = fetch_close(alt)
        if not close.empty:
            ticker = alt

    if close.empty:
        print(f"\nCould not find data for {ticker}.")
        print("Check the Yahoo Finance ticker. Indian NSE stocks need .NS, BSE need .BO, indices need ^ e.g. ^NSEI")
        return

    last_price = float(close.iloc[-1])
    print(f"\n{ticker} | Last price: {last_price:.2f} | Data: {close.index[0].date()} to {close.index[-1].date()} | Days: {len(close)}")

    # 3. Returns - log returns work best for parametric VaR/ES
    returns = np.log(close / close.shift(1)).dropna()

    # 4. Historical VaR / ES
    var_hist_ret = -np.percentile(returns, alpha * 100)
    tail_losses = returns[returns <= -var_hist_ret]
    es_hist_ret = -tail_losses.mean()

    # 5. Parametric (Normal) VaR / ES
    mu = returns.mean()
    sigma = returns.std()
    z = norm.ppf(alpha)  # e.g. -1.645 for 95%
    var_param_ret = -(mu + sigma * z)
    es_param_ret = -(mu - sigma * norm.pdf(z) / alpha)

    # 6. Convert to money
    results = pd.DataFrame({
        "Method": ["Historical", "Parametric (Normal)"],
        "VaR (%)": [var_hist_ret * 100, var_param_ret * 100],
        "ES (%)": [es_hist_ret * 100, es_param_ret * 100],
        "VaR (amount)": [var_hist_ret * investment, var_param_ret * investment],
        "ES (amount)": [es_hist_ret * investment, es_param_ret * investment],
    })

    print(f"\n1-day VaR / ES at {confidence*100:.0f}% confidence on {investment:,.0f} investment:")
    print(results.round(2).to_string(index=False))

    # Also useful: 10-day scaled by sqrt(time)
    print(f"\n10-day Historical VaR (approx): {var_hist_ret * np.sqrt(10) * investment:,.2f}")
    print(f"10-day Historical ES (approx): {es_hist_ret * np.sqrt(10) * investment:,.2f}")

    # 7. Plot
    plt.figure(figsize=(10, 5))
    plt.hist(returns * 100, bins=60, alpha=0.7, edgecolor="black")
    plt.axvline(-var_hist_ret * 100, color="red", linestyle="--", label=f"Historical VaR {confidence*100:.0f}%: {-var_hist_ret*100:.2f}%")
    plt.axvline(-es_hist_ret * 100, color="darkred", linestyle="-", label=f"Historical ES: {-es_hist_ret*100:.2f}%")
    plt.axvline(-var_param_ret * 100, color="orange", linestyle="--", label=f"Parametric VaR: {-var_param_ret*100:.2f}%")
    plt.title(f"Daily Log Returns Distribution - {ticker}")
    plt.xlabel("Daily return (%)")
    plt.ylabel("Frequency")
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
