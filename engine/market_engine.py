#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : market_engine.py
Version : 3.0.0

Purpose
-------
Creates one complete Market Summary from all
Strike Analysis.

This engine converts Strike-level analytics into
one Market-level record.

Input

    FeatureEngine
    StrikeEngine
    WriterEngine
    PressureEngine

Output

    • Market Structure
    • OI Summary
    • Writer Summary
    • Pressure Summary
    • Support
    • Resistance
    • Market Strength
    • Market Bias
    • Market Signal

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class MarketEngine:
    """
    Market Summary Engine

    Produces one summary row
    for the complete option chain.
    """

    # ==========================================================
    # INIT
    # ==========================================================

    def __init__(self):

        pass

    # ==========================================================
    # SAFE DIVIDE
    # ==========================================================

    @staticmethod
    def safe_divide(a, b):

        try:

            if b == 0:

                return 0.0

            return float(a) / float(b)

        except Exception:

            return 0.0

    # ==========================================================
    # BUILD
    # ==========================================================

    def build(

        self,

        feature_df: pd.DataFrame,

        strike_df: pd.DataFrame,

        writer_df: pd.DataFrame,

        pressure_df: pd.DataFrame,

    ) -> pd.DataFrame:

        if strike_df.empty:

            return pd.DataFrame()

        feature = feature_df.copy()

        strike = strike_df.copy()

        writer = writer_df.copy()

        pressure = pressure_df.copy()

        # =====================================================
        # RESULT DICTIONARY
        # =====================================================

        market = {}

        # =====================================================
        # BASIC INFORMATION
        # =====================================================

        market["TRADE_DATE"] = strike.iloc[0]["TRADE_DATE"]

        market["SYMBOL"] = strike.iloc[0]["SYMBOL"]

        market["ATM"] = strike.iloc[0]["ATM"]

        market["STRIKE_INTERVAL"] = strike.iloc[0]["STRIKE_INTERVAL"]

        market["SPOT_CLOSE"] = strike.iloc[0]["SPOT_CLOSE"]

        market["FUTURE_CLOSE"] = strike.iloc[0]["FUTURE_CLOSE"]

        market["BASIS"] = strike.iloc[0]["BASIS"]

        # =====================================================
        # BASIC COUNTS
        # =====================================================

        market["TOTAL_OPTION_ROWS"] = len(feature)

        market["TOTAL_STRIKES"] = len(strike)

        market["CALL_ROWS"] = int(

            (feature["OPT_TYPE"] == "CE").sum()

        )

        market["PUT_ROWS"] = int(

            (feature["OPT_TYPE"] == "PE").sum()

        )

        # =====================================================
        # Continue in Part 2
        # =====================================================
        # =====================================================
        # OI SUMMARY
        # =====================================================

        market["TOTAL_CALL_OI"] = float(

            strike["CALL_OI"].sum()

        )

        market["TOTAL_PUT_OI"] = float(

            strike["PUT_OI"].sum()

        )

        market["TOTAL_OI"] = float(

            strike["TOTAL_OI"].sum()

        )

        # =====================================================
        # VOLUME SUMMARY
        # =====================================================

        market["TOTAL_CALL_VOLUME"] = float(

            strike["CALL_VOLUME"].sum()

        )

        market["TOTAL_PUT_VOLUME"] = float(

            strike["PUT_VOLUME"].sum()

        )

        # =====================================================
        # LIQUIDITY SUMMARY
        # =====================================================

        market["TOTAL_CALL_LIQUIDITY"] = float(

            strike["CALL_LIQUIDITY"].sum()

        )

        market["TOTAL_PUT_LIQUIDITY"] = float(

            strike["PUT_LIQUIDITY"].sum()

        )

        # =====================================================
        # PREMIUM SUMMARY
        # =====================================================

        market["TOTAL_CALL_PREMIUM"] = float(

            strike["CALL_PREMIUM"].sum()

        )

        market["TOTAL_PUT_PREMIUM"] = float(

            strike["PUT_PREMIUM"].sum()

        )

        # =====================================================
        # NOTIONAL SUMMARY
        # =====================================================

        market["TOTAL_NOTIONAL"] = float(

            strike["TOTAL_NOTIONAL"].sum()

        )

        # =====================================================
        # MAX CALL OI STRIKE
        # =====================================================

        idx = strike["CALL_OI"].idxmax()

        market["MAX_CALL_STRIKE"] = float(

            strike.loc[idx, "STRIKE_PRICE"]

        )

        market["MAX_CALL_OI"] = float(

            strike.loc[idx, "CALL_OI"]

        )

        # =====================================================
        # MAX PUT OI STRIKE
        # =====================================================

        idx = strike["PUT_OI"].idxmax()

        market["MAX_PUT_STRIKE"] = float(

            strike.loc[idx, "STRIKE_PRICE"]

        )

        market["MAX_PUT_OI"] = float(

            strike.loc[idx, "PUT_OI"]

        )

        # =====================================================
        # SUPPORT
        # =====================================================

        idx = strike["SUPPORT_SCORE"].idxmax()

        market["SUPPORT_STRIKE"] = float(

            strike.loc[idx, "STRIKE_PRICE"]

        )

        market["SUPPORT_SCORE"] = float(

            strike.loc[idx, "SUPPORT_SCORE"]

        )

        # =====================================================
        # RESISTANCE
        # =====================================================

        idx = strike["RESISTANCE_SCORE"].idxmax()

        market["RESISTANCE_STRIKE"] = float(

            strike.loc[idx, "STRIKE_PRICE"]

        )

        market["RESISTANCE_SCORE"] = float(

            strike.loc[idx, "RESISTANCE_SCORE"]

        )

        # =====================================================
        # Continue in Part 3
        # =====================================================
        # =====================================================
        # WRITER SUMMARY
        # =====================================================

        market["CALL_WRITER_STRIKE"] = float(

            writer.loc[

                writer["CALL_WRITER_SCORE"].idxmax(),

                "STRIKE_PRICE",

            ]

        )

        market["CALL_WRITER_SCORE"] = float(

            writer["CALL_WRITER_SCORE"].max()

        )

        market["PUT_WRITER_STRIKE"] = float(

            writer.loc[

                writer["PUT_WRITER_SCORE"].idxmax(),

                "STRIKE_PRICE",

            ]

        )

        market["PUT_WRITER_SCORE"] = float(

            writer["PUT_WRITER_SCORE"].max()

        )

        market["TOTAL_CALL_WRITER"] = float(

            writer["CALL_WRITER_SCORE"].sum()

        )

        market["TOTAL_PUT_WRITER"] = float(

            writer["PUT_WRITER_SCORE"].sum()

        )

        # =====================================================
        # WRITER BIAS
        # =====================================================

        if market["TOTAL_PUT_WRITER"] > market["TOTAL_CALL_WRITER"]:

            market["WRITER_BIAS"] = "BULLISH"

        elif market["TOTAL_CALL_WRITER"] > market["TOTAL_PUT_WRITER"]:

            market["WRITER_BIAS"] = "BEARISH"

        else:

            market["WRITER_BIAS"] = "NEUTRAL"

        # =====================================================
        # PRESSURE SUMMARY
        # =====================================================

        idx = pressure["MARKET_PRESSURE_SCORE"].idxmax()

        market["PRESSURE_STRIKE"] = float(

            pressure.loc[idx, "STRIKE_PRICE"]

        )

        market["PRESSURE_ZONE"] = str(

            pressure.loc[idx, "ZONE"]

        )

        market["PRESSURE_SCORE"] = float(

            pressure.loc[idx, "MARKET_PRESSURE_SCORE"]

        )

        market["PRESSURE_BIAS"] = str(

            pressure.loc[idx, "PRESSURE_BIAS"]

        )

        market["PRESSURE_SIGNAL"] = str(

            pressure.loc[idx, "PRESSURE_SIGNAL"]

        )

        # =====================================================
        # SUPPORT / RESISTANCE DISTANCE
        # =====================================================

        atm = market["ATM"]

        interval = market["STRIKE_INTERVAL"]

        if interval > 0:

            market["SUPPORT_DISTANCE"] = round(

                (

                    atm

                    -

                    market["SUPPORT_STRIKE"]

                )

                /

                interval,

                2,

            )

            market["RESISTANCE_DISTANCE"] = round(

                (

                    market["RESISTANCE_STRIKE"]

                    -

                    atm

                )

                /

                interval,

                2,

            )

        else:

            market["SUPPORT_DISTANCE"] = 0.0

            market["RESISTANCE_DISTANCE"] = 0.0

        # =====================================================
        # NEARBY FLAGS
        # =====================================================

        market["SUPPORT_NEARBY"] = (

            "YES"

            if abs(

                market["SUPPORT_DISTANCE"]

            ) <= 2

            else "NO"

        )

        market["RESISTANCE_NEARBY"] = (

            "YES"

            if abs(

                market["RESISTANCE_DISTANCE"]

            ) <= 2

            else "NO"

        )

        # =====================================================
        # Continue in Part 4
        # =====================================================
        # =====================================================
        # OI IMBALANCE
        # =====================================================

        market["OI_IMBALANCE"] = round(

            self.safe_divide(

                market["TOTAL_PUT_OI"] - market["TOTAL_CALL_OI"],

                market["TOTAL_OI"],

            ) * 100,

            2,

        )

        # =====================================================
        # VOLUME IMBALANCE
        # =====================================================

        total_volume = (

            market["TOTAL_CALL_VOLUME"]

            +

            market["TOTAL_PUT_VOLUME"]

        )

        market["VOLUME_IMBALANCE"] = round(

            self.safe_divide(

                market["TOTAL_PUT_VOLUME"]

                -

                market["TOTAL_CALL_VOLUME"],

                total_volume,

            ) * 100,

            2,

        )

        # =====================================================
        # LIQUIDITY IMBALANCE
        # =====================================================

        total_liquidity = (

            market["TOTAL_CALL_LIQUIDITY"]

            +

            market["TOTAL_PUT_LIQUIDITY"]

        )

        market["LIQUIDITY_IMBALANCE"] = round(

            self.safe_divide(

                market["TOTAL_PUT_LIQUIDITY"]

                -

                market["TOTAL_CALL_LIQUIDITY"],

                total_liquidity,

            ) * 100,

            2,

        )

        # =====================================================
        # MARKET CONFIDENCE
        # =====================================================

        market["MARKET_CONFIDENCE"] = round(

            pressure["PRESSURE_CONFIDENCE"].mean(),

            2,

        )

        # =====================================================
        # MARKET STRENGTH
        # =====================================================

        market["MARKET_STRENGTH"] = round(

            pressure["MARKET_PRESSURE_SCORE"].mean(),

            2,

        )

        # =====================================================
        # MARKET SCORE
        # =====================================================

        market["MARKET_SCORE"] = round(

            (

                market["MARKET_CONFIDENCE"]

                +

                market["MARKET_STRENGTH"]

            ) / 2,

            2,

        )

        # =====================================================
        # MARKET BIAS
        # =====================================================

        bullish = 0

        bearish = 0

        if market["WRITER_BIAS"] == "BULLISH":

            bullish += 1

        elif market["WRITER_BIAS"] == "BEARISH":

            bearish += 1

        if market["PRESSURE_BIAS"] == "BULLISH":

            bullish += 1

        elif market["PRESSURE_BIAS"] == "BEARISH":

            bearish += 1

        if market["OI_IMBALANCE"] > 0:

            bullish += 1

        elif market["OI_IMBALANCE"] < 0:

            bearish += 1

        if bullish > bearish:

            market["MARKET_BIAS"] = "BULLISH"

        elif bearish > bullish:

            market["MARKET_BIAS"] = "BEARISH"

        else:

            market["MARKET_BIAS"] = "NEUTRAL"

        # =====================================================
        # MARKET SIGNAL
        # =====================================================

        if (

            market["MARKET_BIAS"] == "BULLISH"

            and

            market["MARKET_SCORE"] >= 70

        ):

            market["MARKET_SIGNAL"] = "STRONG_BUY"

        elif (

            market["MARKET_BIAS"] == "BEARISH"

            and

            market["MARKET_SCORE"] >= 70

        ):

            market["MARKET_SIGNAL"] = "STRONG_SELL"

        elif market["MARKET_BIAS"] == "BULLISH":

            market["MARKET_SIGNAL"] = "BUY"

        elif market["MARKET_BIAS"] == "BEARISH":

            market["MARKET_SIGNAL"] = "SELL"

        else:

            market["MARKET_SIGNAL"] = "NEUTRAL"

        # =====================================================
        # Continue in Part 5
        # =====================================================
        # =====================================================
        # CONVERT TO DATAFRAME
        # =====================================================

        market_df = pd.DataFrame(

            [market]

        )

        # =====================================================
        # COLUMN ORDER
        # =====================================================

        preferred = [

            # BASIC

            "TRADE_DATE",
            "SYMBOL",
            "ATM",
            "STRIKE_INTERVAL",
            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

            # COUNTS

            "TOTAL_OPTION_ROWS",
            "TOTAL_STRIKES",
            "CALL_ROWS",
            "PUT_ROWS",

            # OI

            "TOTAL_CALL_OI",
            "TOTAL_PUT_OI",
            "TOTAL_OI",

            # VOLUME

            "TOTAL_CALL_VOLUME",
            "TOTAL_PUT_VOLUME",

            # LIQUIDITY

            "TOTAL_CALL_LIQUIDITY",
            "TOTAL_PUT_LIQUIDITY",

            # PREMIUM

            "TOTAL_CALL_PREMIUM",
            "TOTAL_PUT_PREMIUM",

            "TOTAL_NOTIONAL",

            # MAX OI

            "MAX_CALL_STRIKE",
            "MAX_CALL_OI",

            "MAX_PUT_STRIKE",
            "MAX_PUT_OI",

            # SUPPORT / RESISTANCE

            "SUPPORT_STRIKE",
            "SUPPORT_SCORE",

            "RESISTANCE_STRIKE",
            "RESISTANCE_SCORE",

            # WRITERS

            "CALL_WRITER_STRIKE",
            "CALL_WRITER_SCORE",

            "PUT_WRITER_STRIKE",
            "PUT_WRITER_SCORE",

            "TOTAL_CALL_WRITER",
            "TOTAL_PUT_WRITER",

            "WRITER_BIAS",

            # PRESSURE

            "PRESSURE_STRIKE",
            "PRESSURE_ZONE",
            "PRESSURE_SCORE",
            "PRESSURE_BIAS",
            "PRESSURE_SIGNAL",

            # DISTANCE

            "SUPPORT_DISTANCE",
            "RESISTANCE_DISTANCE",

            "SUPPORT_NEARBY",
            "RESISTANCE_NEARBY",

            # MARKET

            "OI_IMBALANCE",
            "VOLUME_IMBALANCE",
            "LIQUIDITY_IMBALANCE",

            "MARKET_CONFIDENCE",
            "MARKET_STRENGTH",
            "MARKET_SCORE",

            "MARKET_BIAS",
            "MARKET_SIGNAL",

        ]

        existing = [

            c

            for c in preferred

            if c in market_df.columns

        ]

        remaining = [

            c

            for c in market_df.columns

            if c not in existing

        ]

        market_df = market_df[

            existing +

            remaining

        ]

        # =====================================================
        # CLEANUP
        # =====================================================

        market_df.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        market_df.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # RETURN
        # =====================================================

        return market_df