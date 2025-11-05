

import yfinance as yf
import pandas as pd

def get_spy_data(start='2015-01-01', end='2025-01-01'):
    """
    this retrieves close prices of the SPY ETF within a given time interval (here being the last 10 years)
    
    example output:
    Price            Close
    Ticker             SPY
    Date                  
    2020-01-02  299.406403
    2020-01-03  297.139252
    2020-01-06  298.272858
    2020-01-07  297.434174
    2020-01-08  299.019318
    ...                ...
    2022-12-23  370.189178
    2022-12-27  368.729309
    2022-12-28  364.146881
    2022-12-29  370.701630
    2022-12-30  369.725189
    """
    spy = yf.download('SPY', start=start, end=end)
    spy = spy[['Close']]
    spy.dropna(inplace=True)
    return spy
# functions that use the black-scholes framework to calculate price and delta of a european call option
import numpy as np
from scipy.stats import norm

def black_scholes_price(S, K, T, r, sigma, option_type='call'):
    """
    this function returns the black-scholes price value for a european option.
    
    assumptions used are:
    -interest rate is known and constant throughout time
    -stock follows a random walk in continuous time, and the variance of the stock price 
    follows a log-normal distribution
    -volatility is constant
    -stocks pays no dividends
    -since this is a european option, can only be exercised at at expiration
    
    
    S: current stock price
    K: strike price
    T: time to expiration in years
    r: risk-free interest rate (e.g., 0.01 for 1%)
    sigma: volatility (e.g., 0.2 for 20%)
    option_type: 'call' or 'put' (call option in this case)
    """
    d1 = (np.log(S/K) + (r + sigma**2/2)*T) / (sigma*np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    
    if option_type == "call":
        return  S * norm.cdf(d1) - K * np.exp(-r*T)* norm.cdf(d2)
    elif option_type == "put":
        return  K * np.exp(-r * T)*norm.cdf(-d2) - S*norm.cdf(-d1)
    else:
        raise ValueError("option_type variable must either be a call or a put")
    
def black_scholes_delta(S, K, T, r, sigma, option_type='call'):
    """
    this function returns the black scholes delta value for a european option, which is the rate of change of
    the option price with respect to the stock price. 
    
    assumptions used are:
    -interest rate is known and constant throughout time
    -stock follows a random walk in continuous time, and the variance of the stock price
    follows a log-normal distribution
    -volatility is constant
    -stocks pays no dividends
    -since this is a european option, can only be exercised at at expiration
    

    S: current stock price
    K: strike price
    T: time to expiration in years
    r: risk-free interest rate (e.g., 0.01 for 1%)
    sigma: volatility (e.g., 0.2 for 20%)
    option_type: 'call' or 'put' (call option in this case)
    """
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    if option_type == "call":
        return norm.cdf(d1)
    elif option_type == "put":
        return -norm.cdf(-d1)
    else:
        raise ValueError("option_type variable must either be a call or a put")

import matplotlib.pyplot as plt

# constants we use
T = 30 / 365    # simulating one month expiry
r = 0.01        # risk-free rate
sigma = 0.2     # volatility

# getting the SPY close prices with yahoo finance
df = get_spy_data()
df['Close'] = df['Close'].astype(float)
df = df.reset_index(drop=False)  # make date a column instead of index
df['DaysToExpiry'] = df.index.map(lambda i: 30 - (i % 30))
df['T'] = df['DaysToExpiry'] / 365
df['T'] = df['T'].astype(float)

df['Delta'] = df.apply(lambda row: black_scholes_delta(
    S=float(row['Close']),
    K=float(row['Close']),         # strike price matches the close price, so it is at the money
    T=float(row['T']),
    r=0.01,
    sigma=0.2
), axis=1)

df['Price'] = df.apply(lambda row: black_scholes_price(
    S=float(row['Close']),
    K=float(row['Close']),         # strike price matches the close price, so it is at the money
    T=float(row['T']),
    r=0.01,
    sigma=0.2
), axis=1)

# reset index for precaution
df = df.reset_index(drop=True)

# generating the double axes plot
fig, ax1 = plt.subplots(figsize=(16, 8))

# plotting delta
ax1.set_xlabel('Date', fontsize=14)
ax1.set_ylabel('Delta', color='tab:blue', fontsize=14)
ax1.plot(df['Date'], df['Delta'], color='tab:blue', linewidth=2.0, label='Delta')
ax1.tick_params(axis='y', labelcolor='tab:blue', labelsize=12)
ax1.tick_params(axis='x', labelsize=12)
ax1.set_ylim(0.49, 0.55)

# adding vertical lines every 30 days (option "roll" markers)
for i in range(0, len(df), 30):
    ax1.axvline(x=df['Date'][i], color='gray', linestyle='--', linewidth=0.8, alpha=0.5)

# plotting price as the second axes
ax2 = ax1.twinx()
ax2.set_ylabel('Option Price ($)', color='tab:orange', fontsize=14)
ax2.plot(df['Date'], df['Price'], color='tab:orange', linewidth=2.0, label='Option Price')
ax2.tick_params(axis='y', labelcolor='tab:orange', labelsize=12)
ax2.set_ylim(0, df['Price'].max() * 1.1)

# annotating a price peak
peak_idx = df['Price'].idxmax()
peak_date = df['Date'][peak_idx]
peak_price = df['Price'][peak_idx]

ax2.plot(peak_date, peak_price, marker='o', color='red', markersize=9, label='Peak Option Price')

# creating a legend from both axes
lines_1, labels_1 = ax1.get_legend_handles_labels()
lines_2, labels_2 = ax2.get_legend_handles_labels()
ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='best')

# title and final formatting
plt.title('SPY ETF 30-Day ATM Call Option: Delta and Price Over Last Decade (Black-Scholes)', fontsize=12)
plt.grid(True)
plt.tight_layout()
plt.show()    