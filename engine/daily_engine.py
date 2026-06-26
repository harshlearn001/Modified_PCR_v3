#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : daily_engine.py

Purpose
-------
Loads one trading day of

    • Option Data
    • Future Data
    • Spot Data

Returns validated DataFrames.

Author : Harshal + ChatGPT
============================================================
"""

from pathlib import Path
import pandas as pd

from config.settings import (
    OPTION_INDEX_DIR,
    OPTION_STOCK_DIR,
    FUTURE_INDEX_DIR,
    FUTURE_STOCK_DIR,
    SPOT_INDEX_DIR,
    SPOT_STOCK_DIR,
)

from engine.validator import DataValidator


class DailyEngine:

    def __init__(self):

        self.validator = DataValidator()

    # =====================================================
    # LOAD OPTION
    # =====================================================

    def load_option(
        self,
        symbol: str,
        index: bool = True,
    ) -> pd.DataFrame:

        folder = OPTION_INDEX_DIR if index else OPTION_STOCK_DIR

        file = folder / f"{symbol}.parquet"

        if not file.exists():
            raise FileNotFoundError(file)

        df = pd.read_parquet(file)

        df.columns = df.columns.str.upper()

        self.validator.validate_option(df)

        return df

    # =====================================================
    # LOAD FUTURE
    # =====================================================

    def load_future(
        self,
        symbol: str,
        index: bool = True,
    ) -> pd.DataFrame:

        folder = FUTURE_INDEX_DIR if index else FUTURE_STOCK_DIR

        file = folder / f"{symbol}.csv"

        if not file.exists():
            raise FileNotFoundError(file)

        df = pd.read_csv(file)

        df.columns = df.columns.str.upper()

        self.validator.validate_future(df)

        return df

    # =====================================================
    # LOAD SPOT
    # =====================================================

    def load_spot(
        self,
        symbol: str,
        index: bool = True,
    ) -> pd.DataFrame:

        folder = SPOT_INDEX_DIR if index else SPOT_STOCK_DIR

        file = folder / f"{symbol}.csv"

        if not file.exists():
            raise FileNotFoundError(file)

        df = pd.read_csv(file)

        df.columns = df.columns.str.upper()

        self.validator.validate_spot(df)

        return df

    # =====================================================
    # AVAILABLE DATES
    # =====================================================

    def available_dates(
        self,
        symbol: str,
        index: bool = True,
    ):

        option = self.load_option(symbol, index)

        return sorted(option["TRADE_DATE"].unique())

    # =====================================================
    # LATEST TRADE DATE
    # =====================================================

    def latest_trade_date(
        self,
        symbol: str,
        index: bool = True,
    ) -> int:

        option = self.load_option(symbol, index)

        return int(option["TRADE_DATE"].max())

    # =====================================================
    # PREVIOUS TRADE DATE
    # =====================================================

    def previous_trade_date(
        self,
        symbol: str,
        trade_date: int,
        index: bool = True,
    ) -> int:

        option = self.load_option(symbol, index)

        previous = option.loc[
            option["TRADE_DATE"] < trade_date,
            "TRADE_DATE",
        ]

        if previous.empty:
            raise ValueError(
                f"No previous trade date found before {trade_date}"
            )

        return int(previous.max())

    # =====================================================
    # NEAREST OPTION EXPIRY
    # =====================================================

    def nearest_option_expiry(
        self,
        option_df: pd.DataFrame,
    ) -> pd.DataFrame:

        expiry = option_df["EXP_DATE"].min()

        return option_df[
            option_df["EXP_DATE"] == expiry
        ].copy()

    # =====================================================
    # NEAREST FUTURE EXPIRY
    # =====================================================

    def nearest_future_expiry(
        self,
        future_df: pd.DataFrame,
    ) -> pd.DataFrame:

        expiry = future_df["EXP_DATE"].min()

        return future_df[
            future_df["EXP_DATE"] == expiry
        ].copy()

    # =====================================================
    # LOAD SINGLE DAY
    # =====================================================

    def load_day(
        self,
        symbol: str,
        trade_date,
        index: bool = True,
    ):

        option = self.load_option(symbol, index)
        future = self.load_future(symbol, index)
        spot = self.load_spot(symbol, index)

        option = option[
            option["TRADE_DATE"] == trade_date
        ].copy()

        future = future[
            future["TRADE_DATE"] == trade_date
        ].copy()

        if "TRADE_DATE" in spot.columns:

            spot = spot[
                spot["TRADE_DATE"] == trade_date
            ].copy()

        elif "DATE" in spot.columns:

            spot = spot[
                spot["DATE"] == trade_date
            ].copy()

        option = self.nearest_option_expiry(option)
        future = self.nearest_future_expiry(future)

        option.reset_index(drop=True, inplace=True)
        future.reset_index(drop=True, inplace=True)
        spot.reset_index(drop=True, inplace=True)

        return option, future, spot