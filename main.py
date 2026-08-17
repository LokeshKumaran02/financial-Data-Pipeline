import logging
import time
from config.settings import settings
from src.database import DatabaseManager
from src.ingestion import IngestionEngine
from src.transformation import DataTransformer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M%S"
)
logger=logging.getLogger("PipelineRunner")

def run_pipeline():
    start_time=time.time()
    logger.info("Starting Automated Financial Data Pipeline...")
    
    ingest_engine=IngestionEngine(period=settings.DATA_PERIOD, interval=settings.DATA_INTERVAL)
    transformer=DataTransformer()
    db_manager=DatabaseManager(db_uri=settings.DB_URI)
    
    successful_runs=0
    
    for symbol in settings.TICKERS:
        clean_symbol=symbol.strip().upper()
        logger.info("---- Processing TICKER: %s ------", clean_symbol)
        
        try:
            
            raw_data=ingest_engine.fetch_ticker_data(clean_symbol)
            if raw_data is None:
                logger.warning("Skipping %s due to ingestion failure.", clean_symbol)
                continue
            
            transformed_data=transformer.process_data(raw_data)
            if transformed_data is None:
                logger.warning("Skipping %s due to transformation failure.", clean_symbol)
                continue
            
            loaded=db_manager.load_data(transformed_data)
            if not loaded:
                logger.warning("Skipping %s due to transformation failure.", clean_symbol)
                continue
            
            successful_runs+=1
            
            analysis_df=db_manager.run_window_analysis(clean_symbol)
            if analysis_df is not None:
                print(f"\n[Latest 5 Analytical Records for{clean_symbol}]:")
                print(analysis_df.head(5)[["symbol","date","close","sma_20","rsi_14","sql_7day_rolling_avg","prev_day_close"]])
                print("-"*80)
                
        except Exception as err:
            logger.error("Unexpected pipeline error for %s: %s", clean_symbol, str(err), exc_info=True)
    
    
    elapsed_time=round(time.time()-start_time,2)
    logger.info("Pipeline completed. Successfully processed %d/%d tickers in %s seconds.", successful_runs, len(settings.TICKERS), elapsed_time)
    
if __name__ =="__main__":
    run_pipeline()
                