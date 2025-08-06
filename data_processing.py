import pandas as pd

def filter_transactions(df):
    """
    Filter out "sandwich attack" transactions by removing (slot, signer) groups that contain both 'buy' and 'sell' orders.
    """
    grouped = df.groupby(['slot', 'signer'])['type'].nunique()
    invalid_groups = grouped[grouped > 1].index
    df_filtered = df[~df.set_index(['slot', 'signer']).index.isin(invalid_groups)]
    return df_filtered

def normalize_id(x):
    """
    Normalize transaction IDs to remove duplicate entries.
    """
    parts = x.split('_')
    last_two = sorted(parts[-2:])
    new_parts = parts[:-2] + last_two
    return '_'.join(new_parts)

def clean_data(df):
    """
    Perform data cleaning steps.
    """
    df[['price_usd', 'base_amount', 'quote_amount', 'circulating_supply']] = df[['price_usd', 'base_amount', 'quote_amount', 'circulating_supply']].astype(float)
    df['volume_X'] = df['price_usd'] * df['base_amount']
    df = df[df['volume_X'] > 0.001]
    df['normalized_id'] = df['id'].apply(normalize_id)
    df = df.drop_duplicates(subset='normalized_id').drop(columns='normalized_id')
    df = filter_transactions(df)
    df['marketcap_usd'] = df['price_usd'] * df['circulating_supply']
    return df