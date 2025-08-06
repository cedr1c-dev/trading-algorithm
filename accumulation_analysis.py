import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import matplotlib.pyplot as plt

def identify_accumulation_zone(data, price_window=20, max_non_conforming=3):
    """
    Identify initial accumulation zones.
    """
    price_range = data.rolling(window=price_window).max() - data.rolling(window=price_window).min()
    price_mean = data.mean()
    initial_accumulation_zones = (price_range < price_mean * 0.3)
    
    final_accumulation_zones = np.zeros(len(data), dtype=bool)
    i = 0
    while i < len(data):
        if initial_accumulation_zones[i]:
            final_accumulation_zones[i] = True
            i += 1
        else:
            non_conforming_count = 0
            for j in range(1, max_non_conforming + 1):
                if i + j < len(data) and not initial_accumulation_zones[i + j]:
                    non_conforming_count += 1
                else:
                    break
            if non_conforming_count == max_non_conforming:
                i += max_non_conforming
            else:
                final_accumulation_zones[i] = True
                i += 1
    return final_accumulation_zones

def optimizing_v2(df, threshold=1.2, sudden_change_threshold=0.05):
    """
    Optimize and extend accumulation zones based on multiple complex conditions.
    """
    df_copy = df.copy()
    scaler = MinMaxScaler()
    df_copy['close_scaled'] = scaler.fit_transform(df_copy[['close']])

    # Initialize zones
    df_copy['is_less_than_threshold'] = False
    df_copy['is_sudden_change'] = False
    df_copy['extended_sudden_change'] = False
    df_copy['merged_zones'] = False

    # Identify abrupt change points
    for i in range(1, len(df_copy)):
        prev_close_scaled = df_copy['close_scaled'].iloc[i-1]
        current_close_scaled = df_copy['close_scaled'].iloc[i]
        if abs(current_close_scaled - prev_close_scaled) > sudden_change_threshold:
            df_copy['is_sudden_change'].iloc[i] = True

    # Identify initial zones based on threshold
    for i in range(1, len(df_copy)):
        if df_copy['close'].iloc[i] / df_copy['close'].iloc[i-1] < threshold:
            df_copy['is_less_than_threshold'].iloc[i] = True

    # Expand abrupt change zones
    for i in range(len(df_copy)):
        if df_copy['is_sudden_change'].iloc[i]:
            df_copy.loc[df_copy.index[max(0, i-2):min(len(df_copy), i+3)], 'extended_sudden_change'] = True

    # Merge zones
    current_zone = False
    for i in range(len(df_copy)):
        is_in_sudden_zone = df_copy['extended_sudden_change'].iloc[i]
        is_in_threshold_zone = df_copy['is_less_than_threshold'].iloc[i]

        if is_in_threshold_zone and not is_in_sudden_zone:
            current_zone = True
        elif is_in_sudden_zone:
            current_zone = False

        df_copy['merged_zones'].iloc[i] = current_zone

    # Remove accumulation zones that are too short
    zone_started = False
    zone_start_index = 0
    min_zone_length = 5

    for i in range(len(df_copy)):
        if df_copy['merged_zones'].iloc[i] and not zone_started:
            zone_started = True
            zone_start_index = i
        elif not df_copy['merged_zones'].iloc[i] and zone_started:
            zone_started = False
            zone_length = i - zone_start_index
            if zone_length < min_zone_length:
                df_copy.loc[df_copy.index[zone_start_index:i], 'merged_zones'] = False

    if zone_started:
        zone_length = len(df_copy) - zone_start_index
        if zone_length < min_zone_length:
            df_copy.loc[df_copy.index[zone_start_index:], 'merged_zones'] = False

    return df_copy
    
def plot_accumulation_zones(df):
    """
    Plot chart with accumulation zones highlighted.
    """
    plt.figure(figsize=(12, 7))
    plt.plot(df.index, df['close'], label='Giá')
    plt.fill_between(df.index, df['close'], where=df['merged_zones'], color='gray', alpha=0.3, label='Accumulation Zone')
    plt.legend()
    plt.title("Accumulation Zone Chart")
    plt.grid(True)
    plt.show()