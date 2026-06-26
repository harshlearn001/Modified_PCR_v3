#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module  : test_pipeline.py
Version : 3.1.0

Purpose
-------
Complete Integration Test

Runs every engine in sequence using the
latest available trading date.

Author : Harshal + ChatGPT
============================================================
"""

import sys
from pathlib import Path

# ============================================================
# PROJECT ROOT
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ============================================================
# IMPORT ENGINES
# ============================================================

from engine.daily_engine import DailyEngine
from engine.atm_engine import ATMEngine
from engine.feature_engine import FeatureEngine
from engine.oi_engine import OIEngine
from engine.writer_engine import WriterEngine
from engine.strike_engine import StrikeEngine
from engine.strike_score_engine import StrikeScoreEngine
from engine.pressure_engine import PressureEngine
from engine.market_engine import MarketEngine
from engine.pcr_engine import PCREngine
from engine.smart_money_engine import SmartMoneyEngine
from engine.institutional_engine import InstitutionalEngine
from pathlib import Path

OUTPUT_DIR = PROJECT_ROOT / "output" / "csv"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
# ============================================================
# MAIN
# ============================================================

def main():

    SYMBOL = "NIFTY"

    INDEX = True

    # ========================================================
    # DAILY ENGINE
    # ========================================================

    daily = DailyEngine()

    TRADE_DATE = daily.latest_trade_date(

        SYMBOL,

        INDEX,

    )

    PREV_TRADE_DATE = daily.previous_trade_date(

        SYMBOL,

        TRADE_DATE,

        INDEX,

    )

    print("=" * 70)
    print("MODIFIED PCR V3")
    print("FULL PIPELINE")
    print("=" * 70)

    print()

    print(f"Current Trade Date  : {TRADE_DATE}")
    print(f"Previous Trade Date : {PREV_TRADE_DATE}")

    # ========================================================
    # LOAD CURRENT DAY
    # ========================================================

    option_df, future_df, spot_df = daily.load_day(

        SYMBOL,

        TRADE_DATE,

        INDEX,

    )

    # ========================================================
    # LOAD PREVIOUS DAY
    # ========================================================

    prev_option_df, prev_future_df, prev_spot_df = daily.load_day(

        SYMBOL,

        PREV_TRADE_DATE,

        INDEX,

    )

    # ========================================================
    # VALIDATION
    # ========================================================

    print()

    print("=" * 70)
    print("DAILY ENGINE")
    print("=" * 70)

    print("Option Shape :", option_df.shape)
    print("Future Shape :", future_df.shape)
    print("Spot Shape   :", spot_df.shape)

    if option_df.empty:
        raise ValueError("Option dataframe is empty.")

    if future_df.empty:
        raise ValueError("Future dataframe is empty.")

    if spot_df.empty:
        raise ValueError("Spot dataframe is empty.")

    print("✓ Daily Engine")

    # ========================================================
    # ATM ENGINE
    # ========================================================

    atm = ATMEngine()

    future_close = float(

        future_df.iloc[0]["CLOSE_PRICE"]

    )

    atm_df = atm.build(

        option_df,

        future_close,

    )

    atm_price = float(

        atm_df.iloc[0]["ATM"]

    )

    strike_interval = int(

        atm_df.iloc[0]["STRIKE_INTERVAL"]

    )

    print("✓ ATM Engine")

    # ========================================================
    # FEATURE ENGINE
    # ========================================================

    feature = FeatureEngine()

    feature_df = feature.build(

        option_df,

        future_df,

        spot_df,

        atm_price,

        strike_interval,

    )

    print("✓ Feature Engine")

    # ========================================================
    # PREVIOUS FEATURE ENGINE
    # ========================================================

    prev_future_close = float(

        prev_future_df.iloc[0]["CLOSE_PRICE"]

    )

    prev_atm_df = atm.build(

        prev_option_df,

        prev_future_close,

    )

    prev_atm = float(

        prev_atm_df.iloc[0]["ATM"]

    )

    prev_interval = int(

        prev_atm_df.iloc[0]["STRIKE_INTERVAL"]

    )

    prev_feature_df = feature.build(

        prev_option_df,

        prev_future_df,

        prev_spot_df,

        prev_atm,

        prev_interval,

    )

    print("✓ Previous Feature Engine")
    # ========================================================
    # OI ENGINE
    # ========================================================

    oi = OIEngine()

    oi_df = oi.build(

        prev_feature_df,

        feature_df,

    )

    print("✓ OI Engine")

    # ========================================================
    # WRITER ENGINE
    # ========================================================

    writer = WriterEngine()

    writer_df = writer.build(

        oi_df,

    )

    print("✓ Writer Engine")

    # ========================================================
    # STRIKE ENGINE
    # ========================================================

    strike = StrikeEngine()

    strike_df = strike.build(

        writer_df,

    )

    print("✓ Strike Engine")

    # ========================================================
    # STRIKE SCORE ENGINE
    # ========================================================

    strike_score = StrikeScoreEngine()

    score_df = strike_score.build(

        strike_df,

    )

    print("✓ Strike Score Engine")
    # ========================================================
    # PRESSURE ENGINE
    # ========================================================

    pressure = PressureEngine()

    pressure_df = pressure.build(

        strike_df,

        score_df,

        writer_df,

    )

    print("✓ Pressure Engine")

    # ========================================================
    # MARKET ENGINE
    # ========================================================

    market = MarketEngine()

    market_df = market.build(

        feature_df,

        strike_df,

        writer_df,

        pressure_df,

    )

    print("✓ Market Engine")

    # ========================================================
    # PCR ENGINE
    # ========================================================

    pcr = PCREngine()

    pcr_df = pcr.build(

        feature_df,

        strike_df,

        writer_df,

        pressure_df,

        market_df,

    )

    print("✓ PCR Engine")

    # ========================================================
    # SMART MONEY ENGINE
    # ========================================================

    smart = SmartMoneyEngine()

    smart_df = smart.build(

        feature_df,

        strike_df,

        writer_df,

        pressure_df,

        market_df,

        pcr_df,

    )
    
    # ========================================================
    # INSTITUTIONAL ENGINE
    # ========================================================

    institutional = InstitutionalEngine()

    institutional_df = institutional.build(

        market_df,

        pressure_df,

        pcr_df,

        smart_df,

    )

    print("✓ Institutional Engine")

    # ========================================================
    # FINAL OUTPUT
    # ========================================================

    print()

    print("=" * 70)
    print("PIPELINE COMPLETED")
    print("=" * 70)

    print()

    print(institutional_df.T)

    # ========================================================
    # SAVE CSV
    # ========================================================

    OUTPUT_FILES = {

        OUTPUT_DIR / "feature.csv": feature_df,
        OUTPUT_DIR / "oi.csv": oi_df,
        OUTPUT_DIR / "writer.csv": writer_df,
        OUTPUT_DIR / "strike.csv": strike_df,
        OUTPUT_DIR / "strike_score.csv": score_df,
        OUTPUT_DIR / "pressure.csv": pressure_df,
        OUTPUT_DIR / "market.csv": market_df,
        OUTPUT_DIR / "pcr.csv": pcr_df,
        OUTPUT_DIR / "smart_money.csv": smart_df,
        OUTPUT_DIR / "institutional.csv": institutional_df,

    }

    print()

    print("=" * 70)
    print("SAVING CSV FILES")
    print("=" * 70)

    for filepath, dataframe in OUTPUT_FILES.items():

        dataframe.to_csv(
            filepath,
            index=False,
        )

        print(f"✓ {filepath.name}")

    print()

    print("=" * 70)
    print("ALL ENGINES COMPLETED SUCCESSFULLY")
    print("=" * 70)


# ============================================================
# ENTRY
# ============================================================

if __name__ == "__main__":

    main()