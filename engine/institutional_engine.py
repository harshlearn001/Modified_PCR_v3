#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module  : institutional_engine.py

Purpose
-------
Final Institutional Decision Engine.

Consumes

    • Market Engine
    • Pressure Engine
    • PCR Engine
    • Smart Money Engine

Produces

    • Institutional Score
    • Institutional Bias
    • Institutional Signal
    • Confidence
    • Trade Grade

Author : Harshal + ChatGPT
============================================================
"""

import numpy as np
import pandas as pd


class InstitutionalEngine:

    def __init__(self):

        self.version = "3.1"

    # =========================================================
    # BUILD
    # =========================================================

    def build(

        self,

        market_df: pd.DataFrame,

        pressure_df: pd.DataFrame,

        pcr_df: pd.DataFrame,

        smart_df: pd.DataFrame,

    ) -> pd.DataFrame:

        market = market_df.copy()

        pressure = pressure_df.copy()

        pcr = pcr_df.copy()

        smart = smart_df.copy()

        # =====================================================
        # OUTPUT DATAFRAME
        # =====================================================

        df = pd.DataFrame()

        # =====================================================
        # BASIC INFORMATION
        # =====================================================

        df["TRADE_DATE"] = market["TRADE_DATE"]

        df["SYMBOL"] = market["SYMBOL"]

        df["ATM"] = market["ATM"]

        df["SPOT_CLOSE"] = market["SPOT_CLOSE"]

        df["FUTURE_CLOSE"] = market["FUTURE_CLOSE"]

        df["BASIS"] = market["BASIS"]

        # =====================================================
        # ENGINE SCORES
        # =====================================================

        df["MARKET_SCORE"] = market["MARKET_SCORE"]

        df["PRESSURE_SCORE"] = pressure["PRESSURE_SCORE"]

        df["PCR_SCORE"] = pcr["PCR_SCORE"]

        df["SMART_MONEY_SCORE"] = smart["SMART_MONEY_SCORE"]

        # =====================================================
        # ENGINE SIGNALS
        # =====================================================

        df["MARKET_SIGNAL"] = market["MARKET_SIGNAL"]

        df["PRESSURE_SIGNAL"] = pressure["PRESSURE_SIGNAL"]

        df["PCR_SIGNAL"] = pcr["PCR_SIGNAL"]

        df["SMART_SIGNAL"] = smart["FINAL_SIGNAL"]

        # =====================================================
        # ENGINE BIAS
        # =====================================================

        df["MARKET_BIAS"] = market["MARKET_BIAS"]

        df["PRESSURE_BIAS"] = pressure["PRESSURE_BIAS"]

        df["PCR_BIAS"] = pcr["PCR_BIAS"]

        df["SMART_BIAS"] = smart["FINAL_BIAS"]

        # =====================================================
        # CONTINUE IN PART 2
        # =====================================================
        # =====================================================
        # INSTITUTIONAL AGREEMENT
        # =====================================================

        df["BULLISH_COUNT"] = (

            (df["MARKET_SIGNAL"] == "BUY").astype(int)

            +

            (df["PRESSURE_SIGNAL"] == "BUY").astype(int)

            +

            (df["PCR_SIGNAL"] == "BUY").astype(int)

            +

            (df["SMART_SIGNAL"] == "BUY").astype(int)

        )

        df["BEARISH_COUNT"] = (

            (df["MARKET_SIGNAL"] == "SELL").astype(int)

            +

            (df["PRESSURE_SIGNAL"] == "SELL").astype(int)

            +

            (df["PCR_SIGNAL"] == "SELL").astype(int)

            +

            (df["SMART_SIGNAL"] == "SELL").astype(int)

        )

        # =====================================================
        # AGREEMENT LEVEL
        # =====================================================

        df["INSTITUTIONAL_AGREEMENT"] = np.select(

            [

                df["BULLISH_COUNT"] == 4,

                df["BEARISH_COUNT"] == 4,

                df["BULLISH_COUNT"] >= 3,

                df["BEARISH_COUNT"] >= 3,

                df["BULLISH_COUNT"] == 2,

                df["BEARISH_COUNT"] == 2,

            ],

            [

                "VERY_HIGH_BULLISH",

                "VERY_HIGH_BEARISH",

                "BULLISH",

                "BEARISH",

                "WEAK_BULLISH",

                "WEAK_BEARISH",

            ],

            default="MIXED",

        )

        # =====================================================
        # COMBINED SCORE
        # =====================================================

        df["INSTITUTIONAL_SCORE"] = (

            df["MARKET_SCORE"] * 0.15

            + df["PRESSURE_SCORE"] * 0.30

            + df["PCR_SCORE"] * 0.30

            + df["SMART_MONEY_SCORE"] * 0.25

        ).round(2)

        df["INSTITUTIONAL_SCORE"] = (

            df["INSTITUTIONAL_SCORE"]

            .round(2)

        )

        # =====================================================
        # PRELIMINARY BIAS
        # =====================================================

        df["INSTITUTIONAL_BIAS"] = np.where(

            df["BULLISH_COUNT"] > df["BEARISH_COUNT"],

            "BULLISH",

            np.where(

                df["BEARISH_COUNT"] > df["BULLISH_COUNT"],

                "BEARISH",

                "NEUTRAL",

            ),

        )

        # =====================================================
        # PRELIMINARY SIGNAL
        # =====================================================

        df["INSTITUTIONAL_SIGNAL"] = np.where(

            df["INSTITUTIONAL_BIAS"] == "BULLISH",

            "BUY",

            np.where(

                df["INSTITUTIONAL_BIAS"] == "BEARISH",

                "SELL",

                "HOLD",

            ),

        )

        # =====================================================
        # CONTINUE IN PART 3
        # =====================================================
        # =====================================================
        # CONFIDENCE
        # =====================================================

        df["CONFIDENCE"] = (

            df["INSTITUTIONAL_SCORE"]

            *

            (

                np.maximum(

                    df["BULLISH_COUNT"],

                    df["BEARISH_COUNT"],

                )

                / 4

            )

        ).round(2)

        # =====================================================
        # ENTRY SCORE
        # =====================================================

        df["ENTRY_SCORE"] = (

            df["INSTITUTIONAL_SCORE"] * 0.60

            +

            df["CONFIDENCE"] * 0.40

        ).round(2)

        # =====================================================
        # EXIT SCORE
        # =====================================================

        df["EXIT_SCORE"] = (

            100

            -

            df["ENTRY_SCORE"]

        ).round(2)

        # =====================================================
        # RISK SCORE
        # =====================================================

        df["RISK_SCORE"] = (

            100

            -

            df["CONFIDENCE"]

        ).round(2)

        # =====================================================
        # REWARD SCORE
        # =====================================================

        df["REWARD_SCORE"] = (

            df["CONFIDENCE"]

        ).round(2)

        # =====================================================
        # RISK / REWARD
        # =====================================================

        df["RISK_REWARD_RATIO"] = np.where(

            df["RISK_SCORE"] > 0,

            (

                df["REWARD_SCORE"]

                /

                df["RISK_SCORE"]

            ).round(2),

            0,

        )

        # =====================================================
        # TRADE QUALITY
        # =====================================================

        df["TRADE_QUALITY"] = np.select(

            [

                df["ENTRY_SCORE"] >= 85,

                df["ENTRY_SCORE"] >= 70,

                df["ENTRY_SCORE"] >= 55,

                df["ENTRY_SCORE"] >= 40,

            ],

            [

                "A",

                "B",

                "C",

                "D",

            ],

            default="E",

        )

        # =====================================================
        # CONFIDENCE GRADE
        # =====================================================

        df["CONFIDENCE_GRADE"] = np.select(

            [

                df["CONFIDENCE"] >= 90,

                df["CONFIDENCE"] >= 75,

                df["CONFIDENCE"] >= 60,

                df["CONFIDENCE"] >= 45,

            ],

            [

                "VERY_HIGH",

                "HIGH",

                "MEDIUM",

                "LOW",

            ],

            default="VERY_LOW",

        )

        # =====================================================
        # FINAL BIAS
        # =====================================================

        df["FINAL_BIAS"] = df["INSTITUTIONAL_BIAS"]

        df["FINAL_SIGNAL"] = df["INSTITUTIONAL_SIGNAL"]

        # =====================================================
        # CONTINUE IN PART 4
        # =====================================================
        # =====================================================
        # COLUMN ORDER
        # =====================================================

        preferred_columns = [

            "TRADE_DATE",
            "SYMBOL",

            "ATM",
            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

            "MARKET_SCORE",
            "PRESSURE_SCORE",
            "PCR_SCORE",
            "SMART_MONEY_SCORE",

            "BULLISH_COUNT",
            "BEARISH_COUNT",

            "INSTITUTIONAL_AGREEMENT",

            "INSTITUTIONAL_SCORE",

            "CONFIDENCE",

            "ENTRY_SCORE",
            "EXIT_SCORE",

            "RISK_SCORE",
            "REWARD_SCORE",
            "RISK_REWARD_RATIO",

            "TRADE_QUALITY",
            "CONFIDENCE_GRADE",

            "FINAL_BIAS",
            "FINAL_SIGNAL",

        ]

        existing = [

            c

            for c in preferred_columns

            if c in df.columns

        ]

        remaining = [

            c

            for c in df.columns

            if c not in existing

        ]

        df = df[

            existing +

            remaining

        ]

        # =====================================================
        # SORT
        # =====================================================

        if "SYMBOL" in df.columns:

            df = df.sort_values(

                by="SYMBOL"

            )

        df.reset_index(

            drop=True,

            inplace=True,

        )

        # =====================================================
        # CLEANUP
        # =====================================================

        df.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        df.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # ROUND NUMERIC COLUMNS
        # =====================================================

        numeric_cols = df.select_dtypes(

            include="number"

        ).columns

        df[numeric_cols] = df[numeric_cols].round(2)

        # =====================================================
        # RETURN
        # =====================================================

        return df