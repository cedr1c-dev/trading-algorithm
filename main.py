import pandas as pd
from database_connector import execute_query
from data_processing import clean_data
from ohlc_analysis import get_marketcap_ohlc, plot_candlestick
from volume_clustering import find_elbow, cluster_by_volume, plot_clustered_candlestick
from accumulation_analysis import optimizing_v2, plot_accumulation_zones

def main():
    token = '8sbvxVWMExb1HaKbVKwrwevqpRRuGCPRNuDMsnb1vFuP'
    query = f"""
        WITH ranked_transactions AS (
            SELECT 
                t.price_usd, t.timestamp, t.type, t.base_amount, t.signer, 
                t.quote_amount, t.slot, t.dex, t.id, p.circulating_supply,
                ROW_NUMBER() OVER (PARTITION BY t.id ORDER BY t.timestamp ASC) as rn
            FROM solana_pool_history_transaction_v2 t
            JOIN solana_token_pools p ON t.pair = p.id
            WHERE t.pair IN (
                SELECT id FROM solana_token_pools WHERE id = '{token}' 
                UNION 
                SELECT migrated_from_pool FROM solana_token_pools WHERE id = '{token}'
            )
            AND t.type IN ('buy', 'sell')
        )
        SELECT * FROM ranked_transactions WHERE rn = 1 ORDER BY timestamp;
    """
    
    # Step 1: fetch and clean data
    df = execute_query(query)
    if df is not None and not df.empty:
        df_cleaned = clean_data(df)
        
        # Step 2: Analyze OHLC
        df_ohlc = get_marketcap_ohlc(df_cleaned, interval_minutes=1)
        plot_candlestick(df_ohlc, title='Marketcap OHLC Candlestick Chart')
        
        # Step 3: Clustering based on volume
        find_elbow(df_ohlc[['volume']].values)
        num_clusters = 5
        df_clustered = cluster_by_volume(df_ohlc, num_clusters)
        plot_clustered_candlestick(df_clustered, num_clusters)
        
        # Step 4: Detect accumulation zones
        df_accumulation = optimizing_v2(df_ohlc)
        plot_accumulation_zones(df_accumulation)

if __name__ == '__main__':
    main()