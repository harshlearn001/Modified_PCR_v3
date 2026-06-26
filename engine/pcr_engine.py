#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : pcr_engine.py
Version : 3.0.0

Purpose
-------
Institutional PCR Analytics Engine.

Converts complete option-chain information into
advanced Put-Call Ratio analytics.

Unlike traditional PCR, this engine evaluates

    • OI PCR
    • Volume PCR
    • Liquidity PCR
    • Premium PCR

    • ATM PCR

    • Weighted PCR

    • Composite PCR

    • PCR Strength

    • PCR Confidence

    • PCR Bias

    • PCR Signal

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class PCREngine:
    """
    Institutional PCR Engine

    Produces one PCR summary row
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

        market_df: pd.DataFrame,

    ) -> pd.DataFrame:

        if strike_df.empty:

            return pd.DataFrame()

        feature = feature_df.copy()

        strike = strike_df.copy()

        writer = writer_df.copy()

        pressure = pressure_df.copy()

        market = market_df.copy()

        # =====================================================
        # RESULT
        # =====================================================

        pcr = {}

        # =====================================================
        # BASIC INFORMATION
        # =====================================================

        pcr["TRADE_DATE"] = market.iloc[0]["TRADE_DATE"]

        pcr["SYMBOL"] = market.iloc[0]["SYMBOL"]

        pcr["ATM"] = market.iloc[0]["ATM"]

        pcr["STRIKE_INTERVAL"] = market.iloc[0]["STRIKE_INTERVAL"]

        pcr["SPOT_CLOSE"] = market.iloc[0]["SPOT_CLOSE"]

        pcr["FUTURE_CLOSE"] = market.iloc[0]["FUTURE_CLOSE"]

        pcr["BASIS"] = market.iloc[0]["BASIS"]

        # =====================================================
        # TOTALS
        # =====================================================

        total_call_oi = float(

            strike["CALL_OI"].sum()

        )

        total_put_oi = float(

            strike["PUT_OI"].sum()

        )

        total_call_volume = float(

            strike["CALL_VOLUME"].sum()

        )

        total_put_volume = float(

            strike["PUT_VOLUME"].sum()

        )

        total_call_liquidity = float(

            strike["CALL_LIQUIDITY"].sum()

        )

        total_put_liquidity = float(

            strike["PUT_LIQUIDITY"].sum()

        )

        total_call_premium = float(

            strike["CALL_PREMIUM"].sum()

        )

        total_put_premium = float(

            strike["PUT_PREMIUM"].sum()

        )

        # =====================================================
        # STORE TOTALS
        # =====================================================

        pcr["TOTAL_CALL_OI"] = total_call_oi

        pcr["TOTAL_PUT_OI"] = total_put_oi

        pcr["TOTAL_CALL_VOLUME"] = total_call_volume

        pcr["TOTAL_PUT_VOLUME"] = total_put_volume

        pcr["TOTAL_CALL_LIQUIDITY"] = total_call_liquidity

        pcr["TOTAL_PUT_LIQUIDITY"] = total_put_liquidity

        pcr["TOTAL_CALL_PREMIUM"] = total_call_premium

        pcr["TOTAL_PUT_PREMIUM"] = total_put_premium

        # =====================================================
        # Continue in Part 2
        # =====================================================
        # =====================================================
        # OI PCR
        # =====================================================

        pcr["OI_PCR"] = round(

            self.safe_divide(

                total_put_oi,

                total_call_oi,

            ),

            3,

        )

        # =====================================================
        # VOLUME PCR
        # =====================================================

        pcr["VOLUME_PCR"] = round(

            self.safe_divide(

                total_put_volume,

                total_call_volume,

            ),

            3,

        )

        # =====================================================
        # LIQUIDITY PCR
        # =====================================================

        pcr["LIQUIDITY_PCR"] = round(

            self.safe_divide(

                total_put_liquidity,

                total_call_liquidity,

            ),

            3,

        )

        # =====================================================
        # PREMIUM PCR
        # =====================================================

        pcr["PREMIUM_PCR"] = round(

            self.safe_divide(

                total_put_premium,

                total_call_premium,

            ),

            3,

        )

        # =====================================================
        # NET OI
        # =====================================================

        pcr["NET_OI"] = round(

            total_put_oi

            -

            total_call_oi,

            2,

        )

        # =====================================================
        # NET VOLUME
        # =====================================================

        pcr["NET_VOLUME"] = round(

            total_put_volume

            -

            total_call_volume,

            2,

        )

        # =====================================================
        # NET LIQUIDITY
        # =====================================================

        pcr["NET_LIQUIDITY"] = round(

            total_put_liquidity

            -

            total_call_liquidity,

            2,

        )

        # =====================================================
        # NET PREMIUM
        # =====================================================

        pcr["NET_PREMIUM"] = round(

            total_put_premium

            -

            total_call_premium,

            2,

        )

        # =====================================================
        # DIFFERENCE %
        # =====================================================

        pcr["OI_DIFF_PCT"] = round(

            self.safe_divide(

                pcr["NET_OI"],

                total_call_oi,

            ) * 100,

            2,

        )

        pcr["VOLUME_DIFF_PCT"] = round(

            self.safe_divide(

                pcr["NET_VOLUME"],

                total_call_volume,

            ) * 100,

            2,

        )

        pcr["LIQUIDITY_DIFF_PCT"] = round(

            self.safe_divide(

                pcr["NET_LIQUIDITY"],

                total_call_liquidity,

            ) * 100,

            2,

        )

        pcr["PREMIUM_DIFF_PCT"] = round(

            self.safe_divide(

                pcr["NET_PREMIUM"],

                total_call_premium,

            ) * 100,

            2,

        )

        # =====================================================
        # Continue in Part 3
        # =====================================================
        # =====================================================
        # ATM PCR
        # =====================================================

        def calculate_window_pcr(levels):

            window = strike[

                strike["ATM_LEVEL"].isin(levels)

            ]

            if window.empty:

                return 0.0

            call_oi = window["CALL_OI"].sum()

            put_oi = window["PUT_OI"].sum()

            return round(

                self.safe_divide(

                    put_oi,

                    call_oi,

                ),

                3,

            )

        # =====================================================
        # INDIVIDUAL ATM LEVELS
        # =====================================================

        pcr["ATM_PCR"] = calculate_window_pcr([0])

        pcr["ATM_PLUS1_PCR"] = calculate_window_pcr([1])

        pcr["ATM_MINUS1_PCR"] = calculate_window_pcr([-1])

        pcr["ATM_PLUS2_PCR"] = calculate_window_pcr([2])

        pcr["ATM_MINUS2_PCR"] = calculate_window_pcr([-2])

        pcr["ATM_PLUS3_PCR"] = calculate_window_pcr([3])

        pcr["ATM_MINUS3_PCR"] = calculate_window_pcr([-3])

        pcr["ATM_PLUS4_PCR"] = calculate_window_pcr([4])

        pcr["ATM_MINUS4_PCR"] = calculate_window_pcr([-4])

        pcr["ATM_PLUS5_PCR"] = calculate_window_pcr([5])

        pcr["ATM_MINUS5_PCR"] = calculate_window_pcr([-5])

        # =====================================================
        # ATM WINDOW PCR
        # =====================================================

        pcr["ATM_WINDOW_PCR"] = calculate_window_pcr(

            [-2, -1, 0, 1, 2]

        )

        # =====================================================
        # NEAR ATM PCR
        # =====================================================

        pcr["NEAR_ATM_PCR"] = calculate_window_pcr(

            [-5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5]

        )

        # =====================================================
        # FAR OTM PCR
        # =====================================================

        far = strike[

            strike["ATM_LEVEL"].abs() > 5

        ]

        if far.empty:

            pcr["FAR_OTM_PCR"] = 0.0

        else:

            pcr["FAR_OTM_PCR"] = round(

                self.safe_divide(

                    far["PUT_OI"].sum(),

                    far["CALL_OI"].sum(),

                ),

                3,

            )

        # =====================================================
        # Continue in Part 4
        # =====================================================
        # =====================================================
        # WEIGHTED PCR
        # =====================================================

        total_weight = strike["TOTAL_OI"].sum()

        if total_weight > 0:

            pcr["WEIGHTED_OI_PCR"] = round(

                (

                    strike["PCR_OI"]

                    *

                    strike["TOTAL_OI"]

                ).sum()

                /

                total_weight,

                3,

            )

            pcr["WEIGHTED_VOLUME_PCR"] = round(

                (

                    strike["PCR_VOLUME"]

                    *

                    strike["TOTAL_VOLUME"]

                ).sum()

                /

                strike["TOTAL_VOLUME"].sum(),

                3,

            ) if strike["TOTAL_VOLUME"].sum() > 0 else 0.0

            pcr["WEIGHTED_LIQUIDITY_PCR"] = round(

                (

                    strike["PCR_LIQUIDITY"]

                    *

                    strike["TOTAL_LIQUIDITY"]

                ).sum()

                /

                strike["TOTAL_LIQUIDITY"].sum(),

                3,

            ) if strike["TOTAL_LIQUIDITY"].sum() > 0 else 0.0

            pcr["WEIGHTED_PREMIUM_PCR"] = round(

                (

                    strike["PCR_PREMIUM"]

                    *

                    strike["TOTAL_PREMIUM"]

                ).sum()

                /

                strike["TOTAL_PREMIUM"].sum(),

                3,

            ) if strike["TOTAL_PREMIUM"].sum() > 0 else 0.0

        else:

            pcr["WEIGHTED_OI_PCR"] = 0.0
            pcr["WEIGHTED_VOLUME_PCR"] = 0.0
            pcr["WEIGHTED_LIQUIDITY_PCR"] = 0.0
            pcr["WEIGHTED_PREMIUM_PCR"] = 0.0

        # =====================================================
        # COMPOSITE PCR
        # =====================================================

        pcr["COMPOSITE_PCR"] = round(

            (

                pcr["OI_PCR"]

                +

                pcr["VOLUME_PCR"]

                +

                pcr["LIQUIDITY_PCR"]

                +

                pcr["PREMIUM_PCR"]

                +

                pcr["ATM_WINDOW_PCR"]

                +

                pcr["WEIGHTED_OI_PCR"]

            )

            / 6,

            3,

        )

        # =====================================================
        # PCR SCORE
        # =====================================================

        deviation = abs(

            pcr["COMPOSITE_PCR"]

            -

            1.0

        )

        pcr["PCR_SCORE"] = round(

            max(

                0,

                100 - deviation * 100,

            ),

            2,

        )

        # =====================================================
        # PCR STRENGTH
        # =====================================================

        pcr["PCR_STRENGTH"] = round(

            abs(

                pcr["COMPOSITE_PCR"]

                -

                1.0

            )

            * 100,

            2,

        )

        # =====================================================
        # PCR CONFIDENCE
        # =====================================================

        pcr["PCR_CONFIDENCE"] = round(

            (

                pcr["PCR_SCORE"]

                * 0.60

                +

                market.iloc[0]["MARKET_CONFIDENCE"]

                * 0.40

            ),

            2,

        )

        # =====================================================
        # PCR BIAS
        # =====================================================

        if pcr["COMPOSITE_PCR"] > 1.05:

            pcr["PCR_BIAS"] = "BULLISH"

        elif pcr["COMPOSITE_PCR"] < 0.95:

            pcr["PCR_BIAS"] = "BEARISH"

        else:

            pcr["PCR_BIAS"] = "NEUTRAL"

        # =====================================================
        # PCR SIGNAL
        # =====================================================

        if (

            pcr["PCR_BIAS"] == "BULLISH"

            and

            pcr["PCR_CONFIDENCE"] >= 70

        ):

            pcr["PCR_SIGNAL"] = "STRONG_BUY"

        elif (

            pcr["PCR_BIAS"] == "BEARISH"

            and

            pcr["PCR_CONFIDENCE"] >= 70

        ):

            pcr["PCR_SIGNAL"] = "STRONG_SELL"

        elif pcr["PCR_BIAS"] == "BULLISH":

            pcr["PCR_SIGNAL"] = "BUY"

        elif pcr["PCR_BIAS"] == "BEARISH":

            pcr["PCR_SIGNAL"] = "SELL"

        else:

            pcr["PCR_SIGNAL"] = "NEUTRAL"

        # =====================================================
        # Continue in Part 5
        # =====================================================
        # =====================================================
        # AGREEMENT
        # =====================================================

        if (

            pcr["PCR_BIAS"] == market.iloc[0]["MARKET_BIAS"]

        ):

            pcr["AGREEMENT"] = "YES"

        else:

            pcr["AGREEMENT"] = "NO"

        # =====================================================
        # FINAL SCORE
        # =====================================================

        pcr["FINAL_SCORE"] = round(

            (

                pcr["PCR_CONFIDENCE"] * 0.60

                +

                market.iloc[0]["MARKET_SCORE"] * 0.40

            ),

            2,

        )

        # =====================================================
        # FINAL RATING
        # =====================================================

        score = pcr["FINAL_SCORE"]

        if score >= 90:

            pcr["FINAL_RATING"] = "★★★★★"

        elif score >= 80:

            pcr["FINAL_RATING"] = "★★★★☆"

        elif score >= 70:

            pcr["FINAL_RATING"] = "★★★☆☆"

        elif score >= 60:

            pcr["FINAL_RATING"] = "★★☆☆☆"

        else:

            pcr["FINAL_RATING"] = "★☆☆☆☆"

        # =====================================================
        # CREATE DATAFRAME
        # =====================================================

        pcr_df = pd.DataFrame(

            [pcr]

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

            # TOTALS

            "TOTAL_CALL_OI",
            "TOTAL_PUT_OI",

            "TOTAL_CALL_VOLUME",
            "TOTAL_PUT_VOLUME",

            "TOTAL_CALL_LIQUIDITY",
            "TOTAL_PUT_LIQUIDITY",

            "TOTAL_CALL_PREMIUM",
            "TOTAL_PUT_PREMIUM",

            # PCR

            "OI_PCR",
            "VOLUME_PCR",
            "LIQUIDITY_PCR",
            "PREMIUM_PCR",

            # NET

            "NET_OI",
            "NET_VOLUME",
            "NET_LIQUIDITY",
            "NET_PREMIUM",

            # DIFF %

            "OI_DIFF_PCT",
            "VOLUME_DIFF_PCT",
            "LIQUIDITY_DIFF_PCT",
            "PREMIUM_DIFF_PCT",

            # ATM PCR

            "ATM_PCR",

            "ATM_MINUS5_PCR",
            "ATM_MINUS4_PCR",
            "ATM_MINUS3_PCR",
            "ATM_MINUS2_PCR",
            "ATM_MINUS1_PCR",

            "ATM_PLUS1_PCR",
            "ATM_PLUS2_PCR",
            "ATM_PLUS3_PCR",
            "ATM_PLUS4_PCR",
            "ATM_PLUS5_PCR",

            "ATM_WINDOW_PCR",
            "NEAR_ATM_PCR",
            "FAR_OTM_PCR",

            # WEIGHTED

            "WEIGHTED_OI_PCR",
            "WEIGHTED_VOLUME_PCR",
            "WEIGHTED_LIQUIDITY_PCR",
            "WEIGHTED_PREMIUM_PCR",

            # FINAL

            "COMPOSITE_PCR",
            "PCR_SCORE",
            "PCR_STRENGTH",
            "PCR_CONFIDENCE",
            "PCR_BIAS",
            "PCR_SIGNAL",

            "AGREEMENT",

            "FINAL_SCORE",
            "FINAL_RATING",

        ]

        existing = [

            c

            for c in preferred

            if c in pcr_df.columns

        ]

        remaining = [

            c

            for c in pcr_df.columns

            if c not in existing

        ]

        pcr_df = pcr_df[

            existing +

            remaining

        ]

        # =====================================================
        # CLEANUP
        # =====================================================

        pcr_df.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        pcr_df.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # RETURN
        # =====================================================

        return pcr_df