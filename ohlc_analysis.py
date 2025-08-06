import pandas as pd
import plotly.graph_objects as go

def get_marketcap_ohlc(df, interval_minutes=5):
    """
    Convert transaction data into OHLC data for market capitalization.
    """
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    df.set_index('timestamp', inplace=True)
    
    interval_str = f'{interval_minutes}T'
    
    ohlc = df['marketcap_usd'].resample(interval_str).ohlc()
    volume = df['quote_amount'].resample(interval_str).sum()
    ohlc['volume'] = volume
    
    ohlc = ohlc.reset_index().dropna()
    return ohlc

def plot_candlestick(ohlc_df, title='Marketcap OHLC Candlestick'):
    """
    Plot OHLC candlestick chart.
    """
    fig = go.Figure(data=[
        go.Candlestick(
            x=ohlc_df['timestamp'],
            open=ohlc_df['open'],
            high=ohlc_df['high'],
            low=ohlc_df['low'],
            close=ohlc_df['close'],
            increasing_line_color='green',
            decreasing_line_color='red'
        )
    ])
    fig.update_layout(
        title=title,
        xaxis_title='Time',
        yaxis_title='Marketcap USD',
        xaxis_rangeslider_visible=False,
        template='plotly_white',
        height=500
    )
    fig.show()