# Automated Financial Data Pipeline

An end-to-end automated financial data pipeline built with Python, Pandas, SQLAlchemy, and SQLite. The system pulls daily historical market data for multiple tickers, cleans and computes rolling financial indicators, persists structured records into a relational database, and executes analytical SQL window functions.

---

## Architecture Overview

```text
Alpha Vantage / YFinance API
          │
          ▼
┌───────────────────────────┐
│ Ingestion Module          │ (yfinance, custom error handling)
└─────────┬─────────────────┘
          ▼
┌───────────────────────────┐
│ Transformation Engine     │ (Pandas, SMA-20, RSI-14, Return Math)
└─────────┬─────────────────┘
          ▼
┌───────────────────────────┐
│ Database Layer            │ (SQLAlchemy, SQLite/PostgreSQL)
└─────────┬─────────────────┘
          ▼
┌───────────────────────────┐
│ Analytical SQL Window     │ (AVG OVER, LAG OVER calculations)
└───────────────────────────┘