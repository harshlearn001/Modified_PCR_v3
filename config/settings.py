#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
Project : Modified_PCR_v3

Module  : settings.py
Version : 3.1.0

Purpose
-------
Central configuration for the entire project.

Uses the MarketForge Master Database as the
single source of truth.

Author : Harshal + ChatGPT
=========================================================
"""

from pathlib import Path

# ==========================================================
# PROJECT ROOT
# ==========================================================

PROJECT_ROOT = Path(r"H:\Modified_PCR_v3")

# ==========================================================
# MARKETFORGE MASTER DATABASE
# ==========================================================

MARKETFORGE_ROOT = Path(r"H:\MarketForge\data\master")

# ==========================================================
# OPTION DATABASE
# ==========================================================

OPTION_ROOT = MARKETFORGE_ROOT / "option_master"

OPTION_INDEX_DIR = OPTION_ROOT / "INDICES"
OPTION_STOCK_DIR = OPTION_ROOT / "STOCKS"

# ==========================================================
# FUTURE DATABASE
# ==========================================================

FUTURE_ROOT = MARKETFORGE_ROOT / "Futures_master"

FUTURE_INDEX_DIR = FUTURE_ROOT / "FUTIDX"
FUTURE_STOCK_DIR = FUTURE_ROOT / "FUTSTK"

# ==========================================================
# SPOT DATABASE
# ==========================================================

SPOT_INDEX_DIR = MARKETFORGE_ROOT / "Indices_master"
SPOT_STOCK_DIR = MARKETFORGE_ROOT / "Equity_stock_master"

# ==========================================================
# OUTPUT
# ==========================================================

OUTPUT_ROOT = PROJECT_ROOT / "output"

CSV_OUTPUT = OUTPUT_ROOT / "csv"
REPORT_OUTPUT = OUTPUT_ROOT / "reports"
LOG_OUTPUT = OUTPUT_ROOT / "logs"

# ==========================================================
# CACHE
# ==========================================================

CACHE_ROOT = PROJECT_ROOT / "cache"

# ==========================================================
# MODELS
# ==========================================================

MODEL_ROOT = PROJECT_ROOT / "models"

# ==========================================================
# DEFAULT SETTINGS
# ==========================================================

DEFAULT_SYMBOL = "NIFTY"

ATM_WINDOW = 5
MAX_OTM = 10

MIN_LIQUIDITY = 100000
MIN_OPEN_INTEREST = 100
MIN_VOLUME = 1

ROUND_DIGITS = 2

# ==========================================================
# CREATE PROJECT DIRECTORIES
# ==========================================================

DIRECTORIES = [

    OUTPUT_ROOT,
    CSV_OUTPUT,
    REPORT_OUTPUT,
    LOG_OUTPUT,

    CACHE_ROOT,

    MODEL_ROOT,

]

for folder in DIRECTORIES:

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

# ==========================================================
# DATABASES
# ==========================================================

DATABASES = {

    "OPTION INDEX": OPTION_INDEX_DIR,
    "OPTION STOCK": OPTION_STOCK_DIR,

    "FUTURE INDEX": FUTURE_INDEX_DIR,
    "FUTURE STOCK": FUTURE_STOCK_DIR,

    "SPOT INDEX": SPOT_INDEX_DIR,
    "SPOT STOCK": SPOT_STOCK_DIR,

}

# ==========================================================
# DATABASE CHECK
# ==========================================================

if __name__ == "__main__":

    print("=" * 60)
    print("Modified_PCR_v3 Settings")
    print("=" * 60)

    for name, folder in DATABASES.items():

        print(f"{name:20} : {folder}")

        if folder.exists():
            print("   ✓ Found")
        else:
            print("   ✗ Not Found")