"""
dashboard/data_loader.py
Cached loaders for cleaned ZippTo Night Owl datasets and pre-verified analytics JSON.
"""

from pathlib import Path
import json
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
RAW_DIR = PROJECT_ROOT / "data" / "raw"


@st.cache_data(show_spinner=False)
def load_delivered_orders() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_DIR / "delivered_orders.csv")
    df["created_at_ist"] = pd.to_datetime(df["created_at_ist"])
    df["daypart"] = df["is_night"].map({1: "Night (00:00–03:59)", 0: "Day (06:00–23:59)"})
    return df


@st.cache_data(show_spinner=False)
def load_store_nights() -> pd.DataFrame:
    return pd.read_csv(CLEAN_DIR / "store_nights.csv")


@st.cache_data(show_spinner=False)
def load_experiment_users() -> pd.DataFrame:
    return pd.read_csv(RAW_DIR / "experiment_assignment.csv")


@st.cache_data(show_spinner=False)
def load_analytics_results() -> dict:
    with open(CLEAN_DIR / "analytics_results.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data(show_spinner=False)
def load_cleaning_audit() -> dict:
    with open(CLEAN_DIR / "cleaning_audit.json", "r", encoding="utf-8") as f:
        return json.load(f)
