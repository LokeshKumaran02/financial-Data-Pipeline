import logging
from typing import Optional
import pandas as pd
from sqlalchemy import create_engine,  text
from sqlalchemy.engine import Engine

logger=logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_uri:str):
        self.db_uri=db_uri
        self.engine: Engine=create_engine(self.db_uri, echo=False)
        logger.info("DatabaseManager initialized with URI: %s", self.db_uri)
        
        
    def load_data(self, df: pd.DataFrame, table_name: str = "daily_stock_prices") -> bool:
        """
        Loads a processed DataFrame into the specified SQL table.
        """
        if df is None or df.empty:
            logger.warning("No data to load into table '%s'.", table_name)
            return False

        try:
            df_to_load = df.copy()
            if "date" in df_to_load.columns:
                df_to_load["date"] = df_to_load["date"].astype(str)

            # engine.begin() ensures the table creation and insert are committed
            with self.engine.begin() as connection:
                df_to_load.to_sql(
                    name=table_name,
                    con=connection,
                    if_exists="replace",
                    index=False
                )
            
            logger.info("Successfully loaded %d records into '%s'.", len(df_to_load), table_name)
            return True

        except Exception as err:
            logger.error("Failed to load data into database: %s", str(err), exc_info=True)
            return False
        
        
    def run_window_analysis(self, symbol:str)->Optional[pd.DataFrame]:
        logger.info("Running SQl window analysis for symbol : %s",symbol)
        
        query = text("""
            SELECT 
                symbol,
                date,
                close,
                sma_20,
                rsi_14,
                -- 7-Day Rolling Moving Average computed via SQL Window Function
                AVG(close) OVER (
                    PARTITION BY symbol 
                    ORDER BY date 
                    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
                ) AS sql_7day_rolling_avg,
                -- Previous Day Close Price
                LAG(close, 1) OVER (
                    PARTITION BY symbol 
                    ORDER BY date
                ) AS prev_day_close
            FROM daily_stock_prices
            WHERE symbol = :symbol
            ORDER BY date DESC
            LIMIT 10;
        """)
        
        try:
            with self.engine.connect() as connection:
                result_df=pd.read_sql_query(
                    sql=query,
                    con=connection,
                    params={"symbol":symbol.upper()}
                )
            return result_df
        except Exception as err:
            logger.error("Failed to execute analytical query fr %s: %s",symbol,str(err), exc_info=True)
            return None
        