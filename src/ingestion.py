import logging
from typing import Optional
import pandas as pd
import yfinance as yf


logger=logging.getLogger(__name__)

class IngestionEngine:
    def __init__(self,period: str="1y",interval:str="1D"):
        self.period=period
        self.interval=interval
    
    def fetch_ticker_data(self,symbol:str)-> Optional[pd.DataFrame]:
        logger.info("Starting data ingestion for symbol: %s",symbol)
        
        try:
            df=yf.download(
                tickers=symbol,
                period=self.period,
                interval=self.interval,
                progress=False,
                auto_adjust=True
            )
            
            if df is None or df.empty:
                logger.warning("No data returned for symbol: %s",symbol)
                return None
            
            if isinstance(df.columns, pd.MultiIndex):
                df.columns=df.columns.get_level_values(0)
                
            df.reset_index(inplace=True)
            df.columns=[str(col).strip().lower() for col in df.columns]
            df["symbol"]=symbol.upper()
            logger.info("successfully fetched %d rows for symbol %s",len(df),symbol)
            return df
        
        except Exception as err:
            logger.error("Erroe occured while fetching %s: %s", symbol, str(err), exc_info=True)
            return None