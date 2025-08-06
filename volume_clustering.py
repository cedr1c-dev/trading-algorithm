import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import plotly.graph_objects as go

def find_elbow(data):
    """
    Use the Elbow method to determine the optimal number of clusters.
    """
    wcss = []
    for k in range(1, 11):
        kmeans = KMeans(n_clusters=k, random_state=0, n_init=10)
        kmeans.fit(data)
        wcss.append(kmeans.inertia_)
    
    plt.plot(range(1, 11), wcss)
    plt.title('Elbow Method')
    plt.xlabel('Number of clusters (K)')
    plt.ylabel('WCSS')
    plt.show()

def cluster_by_volume(df, num_clusters=5):
    """
    Cluster data based on percentage change in price.
    """
    df['percent_change'] = df['close'].pct_change() * 100
    df = df.dropna()
    
    kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init=10)
    df['cluster'] = kmeans.fit_predict(df[['percent_change']])
    return df

def plot_clustered_candlestick(df, num_clusters=5):
    """
    Plot candlestick chart with colored clusters.
    """
    colors = list(mcolors.TABLEAU_COLORS.keys())
    cluster_colors = {i: colors[i] for i in range(num_clusters)}

    fig = go.Figure()
    fig.add_trace(go.Candlestick(
        x=df.index, open=df['open'], high=df['high'], low=df['low'], close=df['close'],
        name='Candlestick'
    ))
    
    for i in range(len(df)):
        fig.add_trace(go.Candlestick(
            x=[df.index[i]], open=[df['open'].iloc[i]], high=[df['high'].iloc[i]],
            low=[df['low'].iloc[i]], close=[df['close'].iloc[i]],
            name=f'Cluster {df["cluster"].iloc[i]}',
            increasing_line_color=mcolors.TABLEAU_COLORS[cluster_colors[df['cluster'].iloc[i]]],
            decreasing_line_color=mcolors.TABLEAU_COLORS[cluster_colors[df['cluster'].iloc[i]]]
        ))

    fig.add_trace(go.Bar(
        x=df.index, y=df['volume'], name='Volume',
        marker_color='rgba(128, 128, 128, 0.6)', yaxis='y2'
    ))
    
    fig.update_layout(
        title='Candlestick chart with volume clusters',
        xaxis_title='Index', yaxis_title='Price',
        yaxis2=dict(title='Volume', overlaying='y', side='right', showgrid=False),
        xaxis_rangeslider_visible=False
    )
    fig.show()