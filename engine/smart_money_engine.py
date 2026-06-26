#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : smart_money_engine.py
Version : 3.0.0

Purpose
-------
Institutional Smart Money Engine.

This is the final decision engine.

It combines

    • Feature Engine
    • OI Engine
    • Writer Engine
    • Strike Engine
    • Strike Score Engine
    • Pressure Engine
    • Market Engine
    • PCR Engine

into one institutional trading decision.

Output

    • Smart Money Bias
    • Institutional Bias
    • Entry Score
    • Exit Score
    • Confidence
    • Risk
    • Reward
    • Trade Rating
    • Final Signal

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class SmartMoneyEngine:
    """
    Institutional Decision Engine

    Produces one final
    institutional decision row.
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

        market_df: pd.DataFrame,

        pcr_df: pd.DataFrame,

    ) -> pd.DataFrame:

        if market_df.empty:

            return pd.DataFrame()

        feature = feature_df.copy()

        strike = strike_df.copy()

        writer = writer_df.copy()

        pressure = pressure_df.copy()

        market = market_df.copy()

        pcr = pcr_df.copy()

        # =====================================================
        # RESULT
        # =====================================================

        smart = {}

        # =====================================================
        # BASIC INFORMATION
        # =====================================================

        smart["TRADE_DATE"] = market.iloc[0]["TRADE_DATE"]

        smart["SYMBOL"] = market.iloc[0]["SYMBOL"]

        smart["ATM"] = market.iloc[0]["ATM"]

        smart["SPOT_CLOSE"] = market.iloc[0]["SPOT_CLOSE"]

        smart["FUTURE_CLOSE"] = market.iloc[0]["FUTURE_CLOSE"]

        smart["BASIS"] = market.iloc[0]["BASIS"]

        # =====================================================
        # MARKET SUMMARY
        # =====================================================

        smart["MARKET_SIGNAL"] = market.iloc[0]["MARKET_SIGNAL"]

        smart["MARKET_BIAS"] = market.iloc[0]["MARKET_BIAS"]

        smart["MARKET_SCORE"] = float(

            market.iloc[0]["MARKET_SCORE"]

        )

        smart["MARKET_CONFIDENCE"] = float(

            market.iloc[0]["MARKET_CONFIDENCE"]

        )

        # =====================================================
        # PCR SUMMARY
        # =====================================================

        smart["PCR_SIGNAL"] = pcr.iloc[0]["PCR_SIGNAL"]

        smart["PCR_BIAS"] = pcr.iloc[0]["PCR_BIAS"]

        smart["PCR_SCORE"] = float(

            pcr.iloc[0]["PCR_SCORE"]

        )

        smart["PCR_CONFIDENCE"] = float(

            pcr.iloc[0]["PCR_CONFIDENCE"]

        )

        # =====================================================
        # Continue in Part 2
        # =====================================================
        # =====================================================
        # PRESSURE SUMMARY
        # =====================================================

        idx = pressure["MARKET_PRESSURE_SCORE"].idxmax()

        smart["PRESSURE_SIGNAL"] = pressure.loc[

            idx,

            "PRESSURE_SIGNAL",

        ]

        smart["PRESSURE_BIAS"] = pressure.loc[

            idx,

            "PRESSURE_BIAS",

        ]

        smart["PRESSURE_SCORE"] = float(

            pressure.loc[

                idx,

                "MARKET_PRESSURE_SCORE",

            ]

        )

        smart["PRESSURE_CONFIDENCE"] = float(

            pressure["PRESSURE_CONFIDENCE"].mean()

        )

        # =====================================================
        # WRITER SUMMARY
        # =====================================================

        smart["CALL_WRITER_SCORE"] = float(

            writer["CALL_WRITER_SCORE"].sum()

        )

        smart["PUT_WRITER_SCORE"] = float(

            writer["PUT_WRITER_SCORE"].sum()

        )

        if (

            smart["PUT_WRITER_SCORE"]

            >

            smart["CALL_WRITER_SCORE"]

        ):

            smart["WRITER_BIAS"] = "BULLISH"

        elif (

            smart["CALL_WRITER_SCORE"]

            >

            smart["PUT_WRITER_SCORE"]

        ):

            smart["WRITER_BIAS"] = "BEARISH"

        else:

            smart["WRITER_BIAS"] = "NEUTRAL"

        # =====================================================
        # SUPPORT / RESISTANCE
        # =====================================================

        smart["SUPPORT"] = float(

            market.iloc[0]["SUPPORT_STRIKE"]

        )

        smart["RESISTANCE"] = float(

            market.iloc[0]["RESISTANCE_STRIKE"]

        )

        smart["SUPPORT_DISTANCE"] = float(

            market.iloc[0]["SUPPORT_DISTANCE"]

        )

        smart["RESISTANCE_DISTANCE"] = float(

            market.iloc[0]["RESISTANCE_DISTANCE"]

        )

        # =====================================================
        # INSTITUTIONAL AGREEMENT
        # =====================================================

        votes = {

            smart["MARKET_BIAS"],

            smart["PCR_BIAS"],

            smart["PRESSURE_BIAS"],

            smart["WRITER_BIAS"],

        }

        if len(votes) == 1:

            smart["INSTITUTIONAL_AGREEMENT"] = "VERY_HIGH"

        elif len(votes) == 2:

            smart["INSTITUTIONAL_AGREEMENT"] = "HIGH"

        elif len(votes) == 3:

            smart["INSTITUTIONAL_AGREEMENT"] = "MEDIUM"

        else:

            smart["INSTITUTIONAL_AGREEMENT"] = "LOW"

        # =====================================================
        # SMART MONEY SCORE
        # =====================================================

        smart["SMART_MONEY_SCORE"] = round(

            (

                smart["MARKET_SCORE"]

                * 0.35

                +

                smart["PCR_SCORE"]

                * 0.25

                +

                smart["PRESSURE_SCORE"]

                * 0.25

                +

                min(

                    smart["CALL_WRITER_SCORE"],

                    100

                )

                * 0.075

                +

                min(

                    smart["PUT_WRITER_SCORE"],

                    100

                )

                * 0.075

            ),

            2,

        )

        # =====================================================
        # INSTITUTIONAL SCORE
        # =====================================================

        smart["INSTITUTIONAL_SCORE"] = round(

            (

                smart["MARKET_CONFIDENCE"]

                +

                smart["PCR_CONFIDENCE"]

                +

                smart["PRESSURE_CONFIDENCE"]

            )

            / 3,

            2,

        )

        # =====================================================
        # Continue in Part 3
        # =====================================================
        # =====================================================
        # ENTRY SCORE
        # =====================================================

        smart["ENTRY_SCORE"] = round(

            (

                smart["SMART_MONEY_SCORE"] * 0.60

                +

                smart["INSTITUTIONAL_SCORE"] * 0.40

            ),

            2,

        )

        # =====================================================
        # EXIT SCORE
        # =====================================================

        smart["EXIT_SCORE"] = round(

            100 - smart["ENTRY_SCORE"],

            2,

        )

        # =====================================================
        # RISK SCORE
        # =====================================================

        agreement_bonus = {

            "VERY_HIGH": 10,

            "HIGH": 5,

            "MEDIUM": 0,

            "LOW": -10,

        }

        risk = (

            100

            - smart["ENTRY_SCORE"]

            - agreement_bonus.get(

                smart["INSTITUTIONAL_AGREEMENT"],

                0,

            )

        )

        smart["RISK_SCORE"] = round(

            np.clip(

                risk,

                0,

                100,

            ),

            2,

        )

        # =====================================================
        # REWARD SCORE
        # =====================================================

        reward = (

            smart["ENTRY_SCORE"]

            + agreement_bonus.get(

                smart["INSTITUTIONAL_AGREEMENT"],

                0,

            )

        )

        smart["REWARD_SCORE"] = round(

            np.clip(

                reward,

                0,

                100,

            ),

            2,

        )

        # =====================================================
        # RISK / REWARD
        # =====================================================

        smart["RISK_REWARD_RATIO"] = round(

            self.safe_divide(

                smart["REWARD_SCORE"],

                smart["RISK_SCORE"],

            ),

            2,

        )

        # =====================================================
        # FINAL BIAS
        # =====================================================

        votes = [

            smart["MARKET_BIAS"],

            smart["PCR_BIAS"],

            smart["PRESSURE_BIAS"],

            smart["WRITER_BIAS"],

        ]

        bullish = votes.count("BULLISH")

        bearish = votes.count("BEARISH")

        if bullish > bearish:

            smart["FINAL_BIAS"] = "BULLISH"

        elif bearish > bullish:

            smart["FINAL_BIAS"] = "BEARISH"

        else:

            smart["FINAL_BIAS"] = "NEUTRAL"

        # =====================================================
        # FINAL SIGNAL
        # =====================================================

        if (

            smart["FINAL_BIAS"] == "BULLISH"

            and

            smart["ENTRY_SCORE"] >= 80

        ):

            smart["FINAL_SIGNAL"] = "STRONG_BUY"

        elif (

            smart["FINAL_BIAS"] == "BEARISH"

            and

            smart["ENTRY_SCORE"] >= 80

        ):

            smart["FINAL_SIGNAL"] = "STRONG_SELL"

        elif smart["FINAL_BIAS"] == "BULLISH":

            smart["FINAL_SIGNAL"] = "BUY"

        elif smart["FINAL_BIAS"] == "BEARISH":

            smart["FINAL_SIGNAL"] = "SELL"

        else:

            smart["FINAL_SIGNAL"] = "NEUTRAL"

        # =====================================================
        # TRADE QUALITY
        # =====================================================

        score = smart["ENTRY_SCORE"]

        if score >= 90:

            smart["TRADE_QUALITY"] = "A+"

        elif score >= 80:

            smart["TRADE_QUALITY"] = "A"

        elif score >= 70:

            smart["TRADE_QUALITY"] = "B"

        elif score >= 60:

            smart["TRADE_QUALITY"] = "C"

        else:

            smart["TRADE_QUALITY"] = "D"

        # =====================================================
        # CONFIDENCE GRADE
        # =====================================================

        conf = smart["INSTITUTIONAL_SCORE"]

        if conf >= 90:

            smart["CONFIDENCE_GRADE"] = "VERY_HIGH"

        elif conf >= 80:

            smart["CONFIDENCE_GRADE"] = "HIGH"

        elif conf >= 70:

            smart["CONFIDENCE_GRADE"] = "MEDIUM"

        elif conf >= 60:

            smart["CONFIDENCE_GRADE"] = "LOW"

        else:

            smart["CONFIDENCE_GRADE"] = "VERY_LOW"

        # =====================================================
        # Continue in Part 4
        # =====================================================
        # =====================================================
        # CREATE DATAFRAME
        # =====================================================

        smart_df = pd.DataFrame(

            [smart]

        )

        # =====================================================
        # COLUMN ORDER
        # =====================================================

        preferred = [

            # BASIC

            "TRADE_DATE",
            "SYMBOL",
            "ATM",
            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

            # MARKET

            "MARKET_SIGNAL",
            "MARKET_BIAS",
            "MARKET_SCORE",
            "MARKET_CONFIDENCE",

            # PCR

            "PCR_SIGNAL",
            "PCR_BIAS",
            "PCR_SCORE",
            "PCR_CONFIDENCE",

            # PRESSURE

            "PRESSURE_SIGNAL",
            "PRESSURE_BIAS",
            "PRESSURE_SCORE",
            "PRESSURE_CONFIDENCE",

            # WRITERS

            "CALL_WRITER_SCORE",
            "PUT_WRITER_SCORE",
            "WRITER_BIAS",

            # LEVELS

            "SUPPORT",
            "RESISTANCE",

            "SUPPORT_DISTANCE",
            "RESISTANCE_DISTANCE",

            # SMART MONEY

            "INSTITUTIONAL_AGREEMENT",

            "SMART_MONEY_SCORE",

            "INSTITUTIONAL_SCORE",

            "ENTRY_SCORE",

            "EXIT_SCORE",

            "RISK_SCORE",

            "REWARD_SCORE",

            "RISK_REWARD_RATIO",

            "FINAL_BIAS",

            "FINAL_SIGNAL",

            "TRADE_QUALITY",

            "CONFIDENCE_GRADE",

        ]

        existing = [

            c

            for c in preferred

            if c in smart_df.columns

        ]

        remaining = [

            c

            for c in smart_df.columns

            if c not in existing

        ]

        smart_df = smart_df[

            existing +

            remaining

        ]

        # =====================================================
        # CLEANUP
        # =====================================================

        smart_df.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        smart_df.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # RETURN
        # =====================================================

        return smart_df