#!/usr/bin/env python
# coding: utf-8

import yfinance as yf
import pandas as pd
import talib
import mplfinance as mpf

import time
from datetime import datetime, timedelta

import os
import streamlit as st
import altair as alt


#!pip install TA-Lib mplfinance streamlit yfinance pandas 
    
def historic_data(symbol="CL=F", period="max", interval="5m", start=None, end=None):

    try:
        if (start):
            df = yf.download(symbol, start=start, end=end, interval=interval)
        else:
            df = yf.download(symbol, period=period, interval=interval)

        cl= list(df.columns.levels[0])
        df.columns = [None] * len(df.columns)
        df = df.drop([0, 1], errors='ignore').reset_index(drop=False)

        df.columns= ['date'] + [x.lower() for x in cl] #, 'close', 'high', 'low', 'open', 'volume']

        # Convertim coloana 'Date' într-un obiect de tip datetime
        df['date'] = pd.to_datetime(df['date'])
        # Setăm coloana 'Date' ca index pentru a ușura manipularea datelor
        df.set_index('date', inplace=True)

        # Calculăm diferența dintre fiecare două timestampuri consecutive
        time_diff = df.index.to_series().diff()

        df = df.resample('5T').last()

        df['open'] = pd.to_numeric(df['open'], errors='coerce')
        df['high'] = pd.to_numeric(df['high'], errors='coerce')
        df['low'] = pd.to_numeric(df['low'], errors='coerce')
        df['close'] = pd.to_numeric(df['close'], errors='coerce')
        df['volume'] = pd.to_numeric(df['volume'], errors='coerce')

        df = df.interpolate(method='linear', limit_direction='both')
        df['date'] = df.index

        df.to_csv("./data/yf_data_"+interval+".csv", index=False)
    except:
        df=pd.read_csv("./data/yf_data_"+interval+".csv")
    return df[['date','open', 'high', 'low', 'close','volume']]

# Function to analyze stock data
def analyze_stock(stock, output_dir):
    try:
        data = yf.download(stock, period='5d', interval='1h')  # Change period to '5d'
    except Exception as e:
        print(f"Error downloading data for {stock}: {e}")
        return []

    if data.empty:
        return []

    cl = list(data.columns.levels[0])
    data.columns = [None] * len(data.columns)
    data = data.drop([0, 1], errors='ignore').reset_index(drop=False)
    data.columns= ['Date'] + [x for x in cl] #, 'close', 'high', 'low', 'open', 'volume']    
    
    data.reset_index(inplace=True)    

    data['Datetime'] = data['Date']
    last_candle_date = data['Date'].iloc[-1]

    results = []
    
    for pattern_name, (pattern_func, explanation, suggestion) in patterns.items():
        result = pattern_func(data['Open'].to_numpy(), data['High'].to_numpy(), data['Low'].to_numpy(), data['Close'].to_numpy())
#        result = pd.DataFrame.from_records(result)
        result=result.tolist()
        if result[-1] != 0:

#        if result.iloc[-1] != 0:
            print('pattern_name:', pattern_name)
            # Save the plot
#            plot_filename = os.path.join(output_dir, f"{stock}_{pattern_name}_{last_candle_date}.png")
#            mpf.plot(data.set_index('Datetime'), type='candle', style='charles', title=f"{stock} - {pattern_name}", savefig=plot_filename)

            results.append({
                'Stock name': stock,
                'Last candle date': last_candle_date,
                'Candle pattern detected': pattern_name,
                'Explanation': explanation,
                'Suggestion': suggestion,
 #               'Plot': plot_filename
            })

    return results


def analyze_stocks(stocks, output_dir):
    all_results = []
    for stock in stocks:
        stock_results = analyze_stock(stock, output_dir)
        all_results.extend(stock_results)
    return all_results

def update_dashboard():
    global old_value
    results = analyze_stocks(stable_sp500_tickers, date_dir)

    # Convert results to DataFrame for better visualization
    df_results = pd.DataFrame(results)

    if (df_results.shape[0]==0):
        print('No data, wait 20 sec')
        time.sleep(20)
        results = analyze_stocks(stable_sp500_tickers, date_dir)
        df_results = pd.DataFrame(results)
        if (df_results.shape[0]==0):
            csv_filename = os.path.join(date_dir, 'stock_analysis_results.csv')
            df_results = pd.read_csv(csv_filename)

    start = (datetime.now()+timedelta(days=-1)).strftime("%Y-%m-%d")
    end = datetime.now().strftime("%Y-%m-%d")
    df_historic_1m = historic_data(symbol="CL=F", period="max", interval="1m", start=start, end=end)

    min_value=df_historic_1m['open'].min()
    max_value=df_historic_1m['open'].max()

    print(min_value, max_value)

    # Save results to a CSV file
    csv_filename = os.path.join(date_dir, 'stock_analysis_results.csv')
    df_results.to_csv(csv_filename, index=False)

    df_results = df_results[['Candle pattern detected', 'Explanation', 'Suggestion']]

    stock = yf.Ticker("CL=F")

    news = stock.news

    print(news)

    # Display results in Streamlit
    refresh_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with placeholder.container():
#        st.write(f"Last updated: {refresh_time}")

        current_value = round(stock.fast_info.last_price,2)
        next_month=(datetime.now().replace(day=1)+timedelta(days=32)) #.replace(day=1)+timedelta(days=-1)
        st.write("### Crude Oil "+next_month.strftime("%B")+" CL=F")
#        st.write(f"Current value: {round(symbol.fast_info.last_price,2)}", f" (Last updated: {refresh_time})")
#        st.write(f"Old value: {old_value}")

        if (old_value == 0):
            old_value = round(stock.fast_info.last_price,2)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric(label="Current value", 
                    value=str(current_value), 
                    delta=(str(round((current_value - old_value),2)) + " ( "+ str(round((current_value - old_value)/old_value*100,2))+'% )')
                    )
        col2.metric("Forecast 5 min", "73.00", "1.2 %")
        col3.metric("Forecast 1 hour", "72.55", "-0.8%")
        col4.metric("Forecast 1 day", "74.33", "1.4%")

#        st.line_chart(df_historic_1m[['date','open']], x="date", y="open")

        old_value = round(stock.fast_info.last_price,2)

        c = alt.Chart(df_historic_1m[['date','open']][-120:]).mark_area(
            color="lightblue",
            interpolate='step-after',
            line=True
            ).encode(
            x='date:T',
            y=alt.Y('open:Q').scale(domain=(min_value*0.99, max_value*1.01), clamp=True)).interactive()
        st.altair_chart(c, use_container_width=True)


        st.dataframe(df_results)

#        for index, row in df_results.iterrows():
#            st.write(f"### {row['Candle pattern detected']}")
#            st.write(f"**Explanation:** {row['Explanation']}")
#            st.write(f"**Suggestion:** {row['Suggestion']}")
#            st.image(row['Plot'], use_column_width=True)



# List of 100 most stable S&P 500 stocks
stable_sp500_tickers = [
    "CL=F"
]


# List of candlestick patterns available in TA-Lib with explanations and suggestions
patterns = {
    'CDL2CROWS': (talib.CDL2CROWS, "Two Crows: Potential bearish reversal pattern.", "Sell stock"),
    'CDL3BLACKCROWS': (talib.CDL3BLACKCROWS, "Three Black Crows: Indicates strong bearish sentiment.", "Sell stock"),
    'CDL3INSIDE': (talib.CDL3INSIDE, "Three Inside Up/Down: Potential trend reversal.", "Watch closely"),
    'CDL3LINESTRIKE': (talib.CDL3LINESTRIKE, "Three-Line Strike: Continuation pattern.", "Hold stock"),
    'CDL3OUTSIDE': (talib.CDL3OUTSIDE, "Three Outside Up/Down: Strong trend reversal.", "Watch closely"),
    'CDL3STARSINSOUTH': (talib.CDL3STARSINSOUTH, "Three Stars In The South: Bullish reversal.", "Buy stock"),
    'CDL3WHITESOLDIERS': (talib.CDL3WHITESOLDIERS, "Three White Soldiers: Indicates strong bullish sentiment.", "Buy stock"),
    'CDLABANDONEDBABY': (talib.CDLABANDONEDBABY, "Abandoned Baby: Strong reversal signal.", "Watch closely"),
    'CDLADVANCEBLOCK': (talib.CDLADVANCEBLOCK, "Advance Block: Potential bearish reversal.", "Sell stock"),
    'CDLBELTHOLD': (talib.CDLBELTHOLD, "Belt-hold: Trend reversal pattern.", "Watch closely"),
    'CDLBREAKAWAY': (talib.CDLBREAKAWAY, "Breakaway: Potential reversal.", "Watch closely"),
    'CDLCLOSINGMARUBOZU': (talib.CDLCLOSINGMARUBOZU, "Closing Marubozu: Continuation pattern.", "Hold stock"),
    'CDLCONCEALBABYSWALL': (talib.CDLCONCEALBABYSWALL, "Concealing Baby Swallow: Bullish reversal.", "Buy stock"),
    'CDLCOUNTERATTACK': (talib.CDLCOUNTERATTACK, "Counterattack: Reversal pattern.", "Watch closely"),
    'CDLDARKCLOUDCOVER': (talib.CDLDARKCLOUDCOVER, "Dark Cloud Cover: Bearish reversal.", "Sell stock"),
    'CDLDOJI': (talib.CDLDOJI, "Doji: Indicates indecision.", "Watch closely"),
    'CDLDOJISTAR': (talib.CDLDOJISTAR, "Doji Star: Potential reversal.", "Watch closely"),
    'CDLDRAGONFLYDOJI': (talib.CDLDRAGONFLYDOJI, "Dragonfly Doji: Bullish reversal.", "Buy stock"),
    'CDLENGULFING': (talib.CDLENGULFING, "Engulfing: Strong reversal pattern.", "Watch closely"),
    'CDLEVENINGDOJISTAR': (talib.CDLEVENINGDOJISTAR, "Evening Doji Star: Bearish reversal.", "Sell stock"),
    'CDLEVENINGSTAR': (talib.CDLEVENINGSTAR, "Evening Star: Bearish reversal.", "Sell stock"),
    'CDLGAPSIDESIDEWHITE': (talib.CDLGAPSIDESIDEWHITE, "Up/Down-gap side-by-side white lines: Continuation pattern.", "Hold stock"),
    'CDLGRAVESTONEDOJI': (talib.CDLGRAVESTONEDOJI, "Gravestone Doji: Bearish reversal.", "Sell stock"),
    'CDLHAMMER': (talib.CDLHAMMER, "Hammer: Bullish reversal.", "Buy stock"),
    'CDLHANGINGMAN': (talib.CDLHANGINGMAN, "Hanging Man: Bearish reversal.", "Sell stock"),
    'CDLHARAMI': (talib.CDLHARAMI, "Harami: Reversal pattern.", "Watch closely"),
    'CDLHARAMICROSS': (talib.CDLHARAMICROSS, "Harami Cross: Stronger reversal pattern.", "Watch closely"),
    'CDLHIGHWAVE': (talib.CDLHIGHWAVE, "High-Wave: Indicates indecision.", "Watch closely"),
    'CDLHIKKAKE': (talib.CDLHIKKAKE, "Hikkake: Continuation pattern.", "Hold stock"),
    'CDLHIKKAKEMOD': (talib.CDLHIKKAKEMOD, "Modified Hikkake: Continuation pattern.", "Hold stock"),
    'CDLHOMINGPIGEON': (talib.CDLHOMINGPIGEON, "Homing Pigeon: Bullish reversal.", "Buy stock"),
    'CDLIDENTICAL3CROWS': (talib.CDLIDENTICAL3CROWS, "Identical Three Crows: Strong bearish reversal.", "Sell stock"),
    'CDLINNECK': (talib.CDLINNECK, "In-Neck: Continuation pattern.", "Hold stock"),
    'CDLINVERTEDHAMMER': (talib.CDLINVERTEDHAMMER, "Inverted Hammer: Bullish reversal.", "Buy stock"),
    'CDLKICKING': (talib.CDLKICKING, "Kicking: Strong trend reversal.", "Watch closely"),
    'CDLKICKINGBYLENGTH': (talib.CDLKICKINGBYLENGTH, "Kicking by length: Reversal pattern.", "Watch closely"),
    'CDLLADDERBOTTOM': (talib.CDLLADDERBOTTOM, "Ladder Bottom: Bullish reversal.", "Buy stock"),
    'CDLLONGLEGGEDDOJI': (talib.CDLLONGLEGGEDDOJI, "Long Legged Doji: Indicates indecision.", "Watch closely"),
    'CDLLONGLINE': (talib.CDLLONGLINE, "Long Line Candle: Indicates strong sentiment.", "Watch closely"),
    'CDLMARUBOZU': (talib.CDLMARUBOZU, "Marubozu: Strong continuation.", "Hold stock"),
    'CDLMATCHINGLOW': (talib.CDLMATCHINGLOW, "Matching Low: Bullish reversal.", "Buy stock"),
    'CDLMATHOLD': (talib.CDLMATHOLD, "Mat Hold: Continuation pattern.", "Hold stock"),
    'CDLMORNINGDOJISTAR': (talib.CDLMORNINGDOJISTAR, "Morning Doji Star: Bullish reversal.", "Buy stock"),
    'CDLMORNINGSTAR': (talib.CDLMORNINGSTAR, "Morning Star: Bullish reversal.", "Buy stock"),
    'CDLONNECK': (talib.CDLONNECK, "On-Neck: Continuation pattern.", "Hold stock"),
    'CDLPIERCING': (talib.CDLPIERCING, "Piercing: Bullish reversal.", "Buy stock"),
    'CDLRICKSHAWMAN': (talib.CDLRICKSHAWMAN, "Rickshaw Man: Indicates indecision.", "Watch closely"),
    'CDLRISEFALL3METHODS': (talib.CDLRISEFALL3METHODS, "Rising/Falling Three Methods: Continuation pattern.", "Hold stock"),
    'CDLSEPARATINGLINES': (talib.CDLSEPARATINGLINES, "Separating Lines: Continuation pattern.", "Hold stock"),
    'CDLSHOOTINGSTAR': (talib.CDLSHOOTINGSTAR, "Shooting Star: Bearish reversal.", "Sell stock"),
    'CDLSHORTLINE': (talib.CDLSHORTLINE, "Short Line Candle: Indicates weak sentiment.", "Watch closely"),
    'CDLSPINNINGTOP': (talib.CDLSPINNINGTOP, "Spinning Top: Indicates indecision.", "Watch closely"),
    'CDLSTALLEDPATTERN': (talib.CDLSTALLEDPATTERN, "Stalled Pattern: Reversal pattern.", "Watch closely"),
    'CDLSTICKSANDWICH': (talib.CDLSTICKSANDWICH, "Stick Sandwich: Bullish reversal.", "Buy stock"),
    'CDLTAKURI': (talib.CDLTAKURI, "Takuri (Dragonfly Doji with very long lower shadow): Bullish reversal.", "Buy stock"),
    'CDLTASUKIGAP': (talib.CDLTASUKIGAP, "Tasuki Gap: Continuation pattern.", "Hold stock"),
    'CDLTHRUSTING': (talib.CDLTHRUSTING, "Thrusting Pattern: Continuation.", "Hold stock"),
    'CDLTRISTAR': (talib.CDLTRISTAR, "Tristar Pattern: Reversal.", "Watch closely"),
    'CDLUNIQUE3RIVER': (talib.CDLUNIQUE3RIVER, "Unique Three River Bottom: Bullish reversal.", "Buy stock"),
    'CDLUPSIDEGAP2CROWS': (talib.CDLUPSIDEGAP2CROWS, "Upside Gap Two Crows: Bearish reversal.", "Sell stock"),
    'CDLXSIDEGAP3METHODS': (talib.CDLXSIDEGAP3METHODS, "Upside/Downside Gap Three Methods: Continuation pattern.", "Hold stock")
}



# Create directories for results
current_date = datetime.now().strftime("%Y-%m-%d")
results_dir = "Results"
date_dir = os.path.join(results_dir, current_date)
os.makedirs(date_dir, exist_ok=True)

# Streamlit setup
st.title("Stock Analysis Dashboard")
st.write("This dashboard updates every minute with the latest stock analysis results.")

placeholder = st.empty()

try:
    df_historic = pd.read_csv("./data/yf_data_1m.csv")
    old_value = df_historic['open'][-1]
except:
    old_value = 0
# Auto-refreshing loop
while True:
    update_dashboard()
    time.sleep(60)
