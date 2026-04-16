
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import datetime

st.set_page_config(page_title="Market Analytics", layout="wide", page_icon="📈")

@st.cache_resource
def init_connection():
    return create_engine("mysql+pymysql://root:priya@localhost/crypto_market")

engine = init_connection()

st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["1. Filters & Data Exploration", "2. SQL Query Runner", "3. Top 3 Crypto Analysis"])


if page == "1. Filters & Data Exploration":
    st.title("📊 Global Markets Snapshot")
    st.markdown("Filter to view aggregated metrics across Cryptocurrency, Commodities, and Stock Indices.")
    
    st.sidebar.header("Date Filters")
    default_start = datetime.date(2025, 4, 15)
    default_end = datetime.date(2026, 1, 31)
    
    date_range = st.sidebar.date_input("Select Date Range", (default_start, default_end))
    
    if len(date_range) == 2:
        start_date, end_date = date_range

       
        avg_btc = pd.read_sql(f"SELECT AVG(price) as avg_p FROM crypto_prices WHERE coin_id='bitcoin' AND DATE(timestamp) BETWEEN '{start_date}' AND '{end_date}'", engine).iloc[0]['avg_p']
        avg_oil = pd.read_sql(f"SELECT AVG(Price) as avg_p FROM oil_prices WHERE Date BETWEEN '{start_date}' AND '{end_date}'", engine).iloc[0]['avg_p']
        avg_sp500 = pd.read_sql(f"SELECT AVG(Close) as avg_p FROM stock_prices WHERE ticker='^GSPC' AND DATE(Date) BETWEEN '{start_date}' AND '{end_date}'", engine).iloc[0]['avg_p']
        avg_nifty = pd.read_sql(f"SELECT AVG(Close) as avg_p FROM stock_prices WHERE ticker='^NSEI' AND DATE(Date) BETWEEN '{start_date}' AND '{end_date}'", engine).iloc[0]['avg_p']

 
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Bitcoin Avg Price", f"₹ {avg_btc:,.2f}" if pd.notnull(avg_btc) else "N/A")
        col2.metric("Crude Oil Avg", f"${avg_oil:,.2f}" if pd.notnull(avg_oil) else "N/A")
        col3.metric("S&P 500 Avg", f"${avg_sp500:,.2f}" if pd.notnull(avg_sp500) else "N/A")
        col4.metric("NIFTY 50 Avg", f"₹ {avg_nifty:,.2f}" if pd.notnull(avg_nifty) else "N/A")

        st.subheader("Daily Market Snapshot (SQL Join)")
        join_query = f"""
        SELECT 
            o.Date AS 'Trading Date', 
            c.price AS 'Bitcoin Price', 
            o.Price AS 'Crude Oil', 
            sg.Close AS 'S&P 500',
            sn.Close AS 'NIFTY 50'
        FROM oil_prices o
        JOIN crypto_prices c ON o.Date = DATE(c.timestamp) AND c.coin_id = 'bitcoin'
        JOIN stock_prices sg ON o.Date = DATE(sg.Date) AND sg.ticker = '^GSPC'
        JOIN stock_prices sn ON o.Date = DATE(sn.Date) AND sn.ticker = '^NSEI'
        WHERE o.Date BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY o.Date DESC
        """
        snapshot_df = pd.read_sql(join_query, engine)
        
        if snapshot_df.empty:
            st.warning("No overlapping data found for these exact dates across all markets (Remember indices are closed on weekends!).")
        else:
            st.dataframe(snapshot_df, use_container_width=True, hide_index=True)



elif page == "2. SQL Query Runner":
    st.title("🖥️ SQL Analytics Runner")
    st.markdown("Execute complex, predefined SQL analytics directly against the backend database.")
    
    queries = {
       
        "1. Calculate the average daily price of Ethereum in the past 1 year": "SELECT AVG(price) AS average_price FROM crypto_prices WHERE coin_id = 'ethereum';",
        "2. Show the daily price trend of Bitcoin in January 2026": "SELECT DATE(timestamp) AS trend_date, AVG(price) AS daily_price FROM crypto_prices WHERE coin_id = 'bitcoin' AND timestamp BETWEEN '2026-01-01' AND '2026-01-31' GROUP BY DATE(timestamp) ORDER BY trend_date ASC;",
        "3. Find the coin with the highest average price over 1 year": "SELECT coin_id, AVG(price) AS highest_avg_price FROM crypto_prices GROUP BY coin_id ORDER BY highest_avg_price DESC LIMIT 1;",
        "4. Get the % change in Bitcoin’s price between May 2025 and March 2026": "SELECT (( (SELECT AVG(price) FROM crypto_prices WHERE coin_id = 'bitcoin' AND timestamp LIKE '2026-03%') - (SELECT AVG(price) FROM crypto_prices WHERE coin_id = 'bitcoin' AND timestamp LIKE '2025-05%')) / (SELECT AVG(price) FROM crypto_prices WHERE coin_id = 'bitcoin' AND timestamp LIKE '2025-05%')) * 100 AS percentage_change;",
        
        # Crypto General Information
        "5. Find the top 3 cryptocurrencies by market cap": "SELECT name, market_cap FROM cryptocurrencies ORDER BY market_cap DESC LIMIT 3;",
        "6. List all coins where circulating supply exceeds 90% of total supply": "SELECT name, circulating_supply, total_supply FROM cryptocurrencies WHERE circulating_supply > 0.90 * total_supply;",
        "7. Get coins that are within 10% of their all-time-high (ATH)": "SELECT name, current_price, ath FROM cryptocurrencies WHERE current_price >= 0.90 * ath;",
        "8. Find the average market cap rank of coins with volume above 1 Billion": "SELECT AVG(market_cap_rank) AS average_rank FROM cryptocurrencies WHERE total_volume > 1000000000;",
        "9. Get the most recently updated coin": "SELECT name, last_updated FROM cryptocurrencies ORDER BY last_updated DESC LIMIT 1;",
        "10. Find the highest daily price of Bitcoin in the last 365 days": "SELECT DATE(timestamp) AS high_date, MAX(price) AS highest_price FROM crypto_prices WHERE coin_id = 'bitcoin';",
        
        # Crude Oil Prices
        "11. Find the highest oil price in the last 5 years": "SELECT MAX(Price) AS highest_price FROM oil_prices WHERE Date >= DATE_SUB(CURDATE(), INTERVAL 5 YEAR);",
        "12. Get the average oil price per year": "SELECT YEAR(Date) AS price_year, AVG(Price) AS average_price FROM oil_prices GROUP BY YEAR(Date) ORDER BY price_year DESC;",
        "13. Show oil prices during COVID crash (March–April 2020)": "SELECT Date, Price FROM oil_prices WHERE Date BETWEEN '2020-03-01' AND '2020-04-30' ORDER BY Date ASC;",
        "14. Find the lowest price of oil in the last 10 years": "SELECT MIN(Price) AS lowest_price FROM oil_prices WHERE Date >= DATE_SUB(CURDATE(), INTERVAL 10 YEAR);",
        "15. Calculate the volatility of oil prices (max-min difference per year)": "SELECT YEAR(Date) AS price_year, (MAX(Price) - MIN(Price)) AS volatility FROM oil_prices GROUP BY YEAR(Date) ORDER BY price_year DESC;",
        
        # Stock Prices
        "16. Get all stock prices for a given ticker (^IXIC)": "SELECT * FROM stock_prices WHERE ticker = '^IXIC' ORDER BY Date DESC LIMIT 100;",
        "17. Find the highest closing price for NASDAQ (^IXIC)": "SELECT MAX(Close) AS highest_close FROM stock_prices WHERE ticker = '^IXIC';",
        "18. List top 5 days with highest price difference (high - low) for S&P 500 (^GSPC)": "SELECT Date, High, Low, (High - Low) AS price_difference FROM stock_prices WHERE ticker = '^GSPC' ORDER BY price_difference DESC LIMIT 5;",
        "19. Get monthly average closing price for each ticker": "SELECT ticker, DATE_FORMAT(Date, '%Y-%m') AS trading_month, AVG(Close) AS avg_monthly_close FROM stock_prices GROUP BY ticker, DATE_FORMAT(Date, '%Y-%m') ORDER BY ticker ASC, trading_month DESC;",
        "20. Get average trading volume of NSEI in 2024": "SELECT AVG(Volume) AS average_volume FROM stock_prices WHERE ticker = '^NSEI' AND YEAR(Date) = 2024;",
        
        # Cross-Market Comparisons (Joins)
        "21. Compare Bitcoin vs Oil average price in 2025": "SELECT AVG(c.price) AS btc_avg_price, AVG(o.Price) AS oil_avg_price FROM crypto_prices c JOIN oil_prices o ON DATE(c.timestamp) = o.Date WHERE c.coin_id = 'bitcoin' AND YEAR(o.Date) = 2025;",
        "22. Check if Bitcoin moves with S&P 500 (side-by-side comparison)": "SELECT s.Date, c.price AS btc_price, s.Close AS sp500_close FROM crypto_prices c JOIN stock_prices s ON DATE(c.timestamp) = DATE(s.Date) WHERE c.coin_id = 'bitcoin' AND s.ticker = '^GSPC' ORDER BY s.Date DESC;",
        "23. Compare Ethereum and NASDAQ daily prices for 2025": "SELECT DATE(s.Date) AS trading_date, c.price AS eth_price, s.Close AS nasdaq_close FROM crypto_prices c JOIN stock_prices s ON DATE(c.timestamp) = DATE(s.Date) WHERE c.coin_id = 'ethereum' AND s.ticker = '^IXIC' AND YEAR(s.Date) = 2025 ORDER BY trading_date ASC;",
        "24. Find days when oil price spiked and compare with Bitcoin price change": "SELECT o.Date, o.Price AS oil_price, c.price AS btc_price FROM oil_prices o JOIN crypto_prices c ON o.Date = DATE(c.timestamp) WHERE c.coin_id = 'bitcoin' ORDER BY o.Price DESC LIMIT 10;",
        "25. Compare top 3 coins daily price trend vs Nifty (^NSEI)": "SELECT s.Date, c.coin_id, c.price AS crypto_price, s.Close AS nifty_close FROM crypto_prices c JOIN stock_prices s ON DATE(c.timestamp) = DATE(s.Date) WHERE s.ticker = '^NSEI' ORDER BY s.Date DESC, c.coin_id;",
        "26. Compare stock prices (^GSPC) with crude oil prices on the same dates": "SELECT o.Date, s.Close AS sp500_close, o.Price AS oil_price FROM stock_prices s JOIN oil_prices o ON DATE(s.Date) = o.Date WHERE s.ticker = '^GSPC' ORDER BY o.Date DESC;",
        "27. Correlate Bitcoin closing price with crude oil closing price (same date)": "SELECT o.Date, c.price AS btc_price, o.Price AS oil_price FROM crypto_prices c JOIN oil_prices o ON DATE(c.timestamp) = o.Date WHERE c.coin_id = 'bitcoin' ORDER BY o.Date DESC;",
        "28. Compare NASDAQ (^IXIC) with Ethereum price trends": "SELECT DATE(s.Date) AS trading_date, c.price AS eth_price, s.Close AS nasdaq_close FROM crypto_prices c JOIN stock_prices s ON DATE(c.timestamp) = DATE(s.Date) WHERE c.coin_id = 'ethereum' AND s.ticker = '^IXIC' ORDER BY trading_date DESC;",
        "29. Join top 3 crypto coins with stock indices for 2025": "SELECT s.Date, c.coin_id, c.price AS crypto_price, s.ticker, s.Close AS stock_close FROM crypto_prices c JOIN stock_prices s ON DATE(c.timestamp) = DATE(s.Date) WHERE YEAR(s.Date) = 2025 ORDER BY s.Date DESC, s.ticker, c.coin_id;",
        "30. Multi-join: stock prices, oil prices, and Bitcoin prices for daily comparison": "SELECT o.Date, c.price AS btc_price, o.Price AS oil_price, s.ticker, s.Close AS stock_close FROM oil_prices o JOIN crypto_prices c ON o.Date = DATE(c.timestamp) JOIN stock_prices s ON o.Date = DATE(s.Date) WHERE c.coin_id = 'bitcoin' ORDER BY o.Date DESC;"
    }
    
    selected_query_name = st.selectbox("Select a SQL Query to Execute", list(queries.keys()))
    selected_sql = queries[selected_query_name]
    
    st.code(selected_sql, language="sql")
    
    if st.button("Run Query 🚀"):
        with st.spinner("Executing..."):
            try:
                result_df = pd.read_sql(selected_sql, engine)
                if result_df.empty:
                    st.warning("Query returned an empty table.")
                else:
                    st.dataframe(result_df, use_container_width=True, hide_index=True)
            except Exception as e:
                st.error(f"SQL Error: {e}")



elif page == "3. Top 3 Crypto Analysis":
    st.title("₿ Cryptocurrency Deep Dive")
    
    st.sidebar.header("Crypto Filters")
    selected_coin = st.sidebar.selectbox("Select Cryptocurrency", ["bitcoin", "ethereum", "tether"])
    
    default_start = datetime.date(2025, 4, 15)
    default_end = datetime.date(2026, 4, 15)
    date_range = st.sidebar.date_input("Date Range", (default_start, default_end))
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        
      
        coin_query = f"""
        SELECT DATE(timestamp) as Date, price 
        FROM crypto_prices 
        WHERE coin_id = '{selected_coin}' 
          AND DATE(timestamp) BETWEEN '{start_date}' AND '{end_date}'
        ORDER BY Date ASC
        """
        coin_df = pd.read_sql(coin_query, engine)
        
        if not coin_df.empty:
            st.subheader(f"Price Trend: {selected_coin.capitalize()}")
            # Setting Date to index forces streamlit to use it for the x-axis
            coin_df.set_index('Date', inplace=True)
            st.line_chart(coin_df['price'])
            
            st.subheader("Daily Price Table")
            # Sorting descending for table viewing
            st.dataframe(coin_df.sort_index(ascending=False), use_container_width=True)
        else:
            st.warning(f"No database records found for {selected_coin} in the selected date range.")

