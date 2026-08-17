import logging
from typing import Optional
import numpy as np
import pandas as pd

logger=logging.getLogger(__name__)

class DataTransformer:
    def __init__(self,sma_window:int=20,rsi_window:int=14):
        self.sma_window=sma_window
        self.rsi_window=rsi_window
        
    def process_data(self, df:pd.DataFrame)-> Optional[pd.DataFrame]:
        if df is None or df.empty:
            logger.warning("Empty")
            return None
        logger.info("Starting data trans.....")
        
        cleaned_df=df.copy()
        cleaned_df["date"]=pd.to_datetime(cleaned_df["date"])
        cleaned_df.sort_values(by="date",ascending=True, inplace=True)
        
        cleaned_df.ffill(inplace=True)
        cleaned_df.bfill(inplace=True)
        
        cleaned_df["daily_return"]=cleaned_df["close"].pct_change()
        
        cleaned_df[f"sma_{self.sma_window}"]=(
            cleaned_df["close"].rolling(window=self.sma_window).mean()
        )
        
        delta=cleaned_df["close"].diff()
        
        gain=delta.where(delta>0,0.0)
        loss=-delta.where(delta<0,0.0)
        
        avg_gain=gain.ewm(com=self.rsi_window-1,min_periods=self.rsi_window).mean()
        avg_loss=loss.ewm(com=self.rsi_window-1,min_periods=self.rsi_window).mean()
        
        rs=avg_gain/avg_loss
        
        cleaned_df[f"rsi_{self.rsi_window}"]=100-(100/(1+rs))
        
        cleaned_df.fillna(0,inplace=True)
        
        logger.info("Transformation complete. Engineered %d columns.", len(cleaned_df.columns))
        return cleaned_df