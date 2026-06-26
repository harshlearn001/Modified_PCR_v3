#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
Project : Modified_PCR_v3

Module : loader.py
Version : 3.0.0

Purpose
-------
Universal Market Data Loader.

Loads

    • Option
    • Future
    • Spot

Supports

    • CSV
    • Parquet

Author : Harshal + ChatGPT
=========================================================
"""

from __future__ import annotations

from pathlib import Path
import pandas as pd

from config.settings import *

from engine.validator import DataValidator


class Loader:

    """
    Universal Loader
    """

    def __init__(self):

        self.validator = DataValidator()

    # =====================================================
    # READ FILE
    # =====================================================

    @staticmethod
    def read(file: Path):

        if not file.exists():

            raise FileNotFoundError(file)

        suffix = file.suffix.lower()

        if suffix == ".csv":

            df = pd.read_csv(file)

        elif suffix == ".parquet":

            df = pd.read_parquet(file)

        else:

            raise ValueError(

                f"Unsupported file : {suffix}"

            )

        df.columns = (

            df.columns

            .str.upper()

            .str.strip()

        )

        return df

    # =====================================================
    # OPTION
    # =====================================================

    def option(

        self,

        symbol: str,

        index=True,

    ):

        folder = (

            OPTION_INDEX_DIR

            if index

            else OPTION_STOCK_DIR

        )

        parquet = folder / f"{symbol}.parquet"

        csv = folder / f"{symbol}.csv"

        if parquet.exists():

            df = self.read(parquet)

        elif csv.exists():

            df = self.read(csv)

        else:

            raise FileNotFoundError(symbol)

        self.validator.validate_option(df)

        return df

    # =====================================================
    # FUTURE
    # =====================================================

    def future(

        self,

        symbol,

        index=True,

    ):

        folder = (

            FUTURE_INDEX_DIR

            if index

            else FUTURE_STOCK_DIR

        )

        csv = folder / f"{symbol}.csv"

        parquet = folder / f"{symbol}.parquet"

        if csv.exists():

            df = self.read(csv)

        elif parquet.exists():

            df = self.read(parquet)

        else:

            raise FileNotFoundError(symbol)

        self.validator.validate_future(df)

        return df

    # =====================================================
    # SPOT
    # =====================================================

    def spot(

        self,

        symbol,

        index=True,

    ):

        folder = (

            SPOT_INDEX_DIR

            if index

            else SPOT_STOCK_DIR

        )

        csv = folder / f"{symbol}.csv"

        parquet = folder / f"{symbol}.parquet"

        if csv.exists():

            df = self.read(csv)

        elif parquet.exists():

            df = self.read(parquet)

        else:

            raise FileNotFoundError(symbol)

        self.validator.validate_spot(df)

        return df

    # =====================================================
    # AVAILABLE DATES
    # =====================================================

    def available_dates(

        self,

        symbol,

        index=True,

    ):

        option = self.option(

            symbol,

            index,

        )

        dates = (

            option["TRADE_DATE"]

            .drop_duplicates()

            .sort_values()

            .tolist()

        )

        return dates

    # =====================================================
    # DATABASE SUMMARY
    # =====================================================

    @staticmethod
    def count(folder: Path):

        if not folder.exists():

            return 0

        return len(

            list(folder.glob("*"))

        )

    def summary(self):

        return {

            "OPTION_INDEX":

                self.count(OPTION_INDEX_DIR),

            "OPTION_STOCK":

                self.count(OPTION_STOCK_DIR),

            "FUTURE_INDEX":

                self.count(FUTURE_INDEX_DIR),

            "FUTURE_STOCK":

                self.count(FUTURE_STOCK_DIR),

            "SPOT_INDEX":

                self.count(SPOT_INDEX_DIR),

            "SPOT_STOCK":

                self.count(SPOT_STOCK_DIR),

        }

    # =====================================================
    # PRINT SUMMARY
    # =====================================================

    def print_summary(self):

        s = self.summary()

        print()

        print("=" * 60)

        print("DATABASE SUMMARY")

        print("=" * 60)

        for k, v in s.items():

            print(

                f"{k:<20} : {v}"

            )

        print("=" * 60)