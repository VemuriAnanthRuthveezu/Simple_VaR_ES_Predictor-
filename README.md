# Simple_VaR_ES_Predictor-
A python model directed towards calculating the VaR and ES for a stock using 10 year closing data with monte carlo simulations
VaR and ES Predictor

BY - Vemuri Ananth Ruthveezu

A simple, interactive Python tool that asks for a ticker for any stock, ETF, or index, downloads its price history from Yahoo Finance, and automatically calculates 1-day Value at Risk (VaR) and Expected Shortfall (ES).
No manual data download. No hardcoded volatility. No bhavcopy files.

**What it does**

For one ticker, one investment amount, and one confidence level, it returns:
•	1-day Historical VaR and ES
•	1-day Parametric (Normal) VaR and ES
•	10-day Historical VaR and ES (approximate)
•	A histogram of daily returns with VaR and ES marked

**Example: TECHM.NS**

Inputs:
Enter ticker: TECHM.NS
Enter investment amount [100000]: 60000
Enter confidence level % [95]: 99
Output:
TECHM.NS | Last price: 945.00 | Data: 2016-12-16 to 2026-12-16 | Days: 2471

1-day VaR / ES at 99% confidence on 60,000 investment:
            Method             VaR (%)   ES (%)     VaR (amount)    ES (amount)
        Historical                 4.71         7.21          2825.94               4323.68
Parametric (Normal)     4.24         4.86          2542.00               2918.34
10-day Historical VaR (approx): 8,936.42
10-day Historical ES (approx): 13,672.67

 <img width="975" height="528" alt="image" src="https://github.com/user-attachments/assets/c6217084-e601-4785-bb65-954737e299ed" />

Chart: Daily Log Returns Distribution - TECHM.NS, with vertical lines for Historical VaR 99% at -4.71%,Historical ES at -7.21%, and Parametric VaR at -4.24%.

**How to read the output**

VaR answers: "What is the worst loss I should expect on a normal bad day?"
ES answers: "If it gets worse than VaR, how bad is it on average?"

Using the TECHM example at 99% confidence on Rs 60,000:
•	Historical VaR of Rs 2,825.94 means: on 99 out of 100 days, the 1-day loss is expected to stay below Rs 2,825.94. On 1 out of 100 days, it can be worse.

•	Historical ES of Rs 4,323.68 means: on those worst 1% of days, the average loss is Rs 4,323.68.

ES is always larger than VaR. That is the point. VaR tells you where the tail starts. ES tells you what the tail actually looks like.
In the TECHM run, Historical ES (7.21%) is much larger than Parametric ES (4.86%). That is because real returns have fatter tails than a Normal distribution assumes. The Normal method underestimates extreme losses for this stock.

**How it works**

1. User inputs
The script asks for three things:
•	Ticker – the stock/ETF name | if not provided takes TCS.NS
•	Investor amount – the total amount invested | if not provided takes 100000
•	Confidence interval – the confidence for testing | if not provided takes 95%
Ticker formats that work:
•	NSE stocks: TECHM.NS, TCS.NS, INFY.NS
•	BSE stocks: TCS.BO
•	US stocks: AAPL, MSFT
•	Indices: ^NSEI for Nifty 50, ^GSPC for S&P 500
•	ETFs: NIFTYBEES.NS
If TECHM is typed without a suffix and it returns no data, the code retries as TECHM.NS automatically.
2. Data download
yf.Ticker(ticker).history(period="10y", auto_adjust=True)
•	10 years of daily Close prices, about 2,500 trading days
•	auto_adjust=True, so prices are adjusted for splits and dividends
•	For TECHM, this gave 2016-12-16 to 2026-12-16, 2,471 days
10 years is a deliberate choice. It includes the COVID crash in 2020, the 2022 fall, and other stress periods, so the historical tail is not based only on a calm market. It is long enough to estimate a 99% tail, but still recent enough to be relevant.
3. Returns
Daily log returns:
returns = log(Close_t / Close_{t-1})
Log returns are used because they add up over time and work better for the Parametric calculation.
4. Historical VaR and ES
No distribution is assumed. The actual past returns are the distribution.
Let alpha = 1 - confidence. For 99% confidence, alpha = 0.01.
•	Historical VaR = - percentile of returns at alpha
•	Historical ES = - mean of all returns worse than -VaR
In code:
var_hist_ret = -np.percentile(returns, alpha * 100)
es_hist_ret = -returns[returns <= -var_hist_ret].mean()
5. Parametric (Normal) VaR and ES
Assumes returns are Normally distributed with mean mu and standard deviation sigma estimated from the 10-year history.
Let z = norm.ppf(alpha), for example -2.33 at 99%.
•	Parametric VaR = -(mu + sigma * z)
•	Parametric ES = -(mu - sigma * pdf(z) / alpha)
In code:
mu = returns.mean()
sigma = returns.std()
z = norm.ppf(alpha)
var_param_ret = -(mu + sigma * z)
es_param_ret = -(mu - sigma * norm.pdf(z) / alpha)
6. Convert to money
VaR (amount) = VaR (%) x investment
ES (amount) = ES (%) x investment
7. 10-day scaling
10-day VaR = 1-day VaR x sqrt(10)
10-day ES = 1-day ES x sqrt(10)
This is the standard square-root-of-time approximation. It assumes returns are independent across days. It is an approximation, not a direct 10-day simulation.
8. Chart
A histogram of daily returns in %, with:
•	Red dashed line: Historical VaR
•	Dark red solid line: Historical ES
•	Orange dashed line: Parametric VaR
If the Historical ES line sits far to the left of the Parametric VaR line, as it does for TECHM, the real tail is fatter than Normal.

**How to run**

Requirements
•	Python 3.9 or later
•	numpy, pandas, matplotlib, yfinance, scipy

**Install**

python -m pip install numpy pandas matplotlib yfinance scipy
In VS Code, make sure you select the same interpreter you installed into:
Ctrl + Shift + P > Python: Select Interpreter

**Run**

python var_es_predictor.py
Then answer the three prompts. The table prints in the terminal and the chart opens in a new window.

**Customisation**

Change the lookback in one place:
def fetch_close(ticker, period="10y"):
Valid yfinance periods are 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max. There is no 15y. For 15 years, use a start date instead of period.
To change the default ticker, investment, or confidence, edit get_ticker() and the input() defaults in main().
To add more confidence levels in one run, loop over [0.90, 0.95, 0.99] and repeat steps 4 to 6 for each.

**Limitations**

Read this before using the numbers for real decisions:
•	Past is not future. Historical VaR assumes the next 10 years will look like the last 10 years. A regime change, a new business model, or a market structure change breaks that.
•	Parametric method assumes Normal returns. Real stock returns have fat tails and volatility clustering. For TECHM, Parametric ES understates the tail by about 33% versus Historical ES. Trust Historical more for tail risk.
•	Single asset only. No portfolio, no correlation, no diversification benefit.
•	10-day scaling is approximate. It assumes independent daily returns. Real returns are not fully independent.
•	No costs, taxes, or liquidity. The model assumes you can sell at the Close price. Large positions, illiquid stocks, and circuit limits can make realised losses worse.
•	Data depends on Yahoo Finance. If Yahoo has a missing day, a bad tick, or a ticker change, the output will reflect that. Always check the Data: line for the date range and day count.

