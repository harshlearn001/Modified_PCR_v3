#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : pressure_engine.py
Version : 3.0.0

Purpose
-------
Calculates market pressure at every strike using

    • Strike Metrics
    • Strike Scores
    • Writer Activity

Output

    • CALL_PRESSURE
    • PUT_PRESSURE
    • NET_PRESSURE
    • TOTAL_PRESSURE

    • PRESSURE_RATIO

    • SUPPORT_PRESSURE
    • RESISTANCE_PRESSURE

    • PRESSURE_BIAS
    • PRESSURE_STRENGTH
    • PRESSURE_CONFIDENCE

    • DOMINANT_PRESSURE

    • PRESSURE_SCORE

    • PRESSURE_SIGNAL

    • STRONG_SUPPORT
    • STRONG_RESISTANCE

    • PRESSURE_RANK

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class PressureEngine:
    """
    Pressure Analysis Engine

    Converts Strike Scores into
    Market Pressure Metrics.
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

        strike_df: pd.DataFrame,

        score_df: pd.DataFrame,

        writer_df: pd.DataFrame,

    ) -> pd.DataFrame:

        if strike_df.empty:

            return pd.DataFrame()

        strike = strike_df.copy()

        score = score_df.copy()

        writer = writer_df.copy()

        # =====================================================
        # REQUIRED COLUMNS
        # =====================================================

        required_score = [

            "STRIKE_PRICE",

            "TOTAL_SCORE",

            "LIQUIDITY_SCORE",

            "TOTAL_OI_SCORE",

            "DISTANCE_SCORE",

            "PCR_SCORE",

        ]

        missing = [

            c

            for c in required_score

            if c not in score.columns

        ]

        if missing:

            raise ValueError(

                "PressureEngine missing score columns:\n"

                +

                "\n".join(missing)

            )

        # =====================================================
        # MERGE SCORE DATA
        # =====================================================

        merge_cols = [

            "STRIKE_PRICE",

        ]

        score_keep = [

            "STRIKE_PRICE",

            "TOTAL_SCORE",

            "LIQUIDITY_SCORE",

            "TOTAL_OI_SCORE",

            "DISTANCE_SCORE",

            "PCR_SCORE",

        ]

        pressure = strike.merge(

            score[score_keep],

            on=merge_cols,

            how="left",

            suffixes=("", "_SCORE"),

        )

        pressure.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # Continue in Part 2
        # =====================================================
        # =====================================================
        # CALL PRESSURE
        # =====================================================

        pressure["CALL_PRESSURE"] = (

            pressure["CALL_OI"]

            * 0.35

            +

            pressure["CALL_ACTIVITY"]

            * 0.25

            +

            pressure["LIQUIDITY_SCORE"]

            * 0.20

            +

            pressure["TOTAL_SCORE"]

            * 0.20

        ).round(2)

        # =====================================================
        # PUT PRESSURE
        # =====================================================

        pressure["PUT_PRESSURE"] = (

            pressure["PUT_OI"]

            * 0.35

            +

            pressure["PUT_ACTIVITY"]

            * 0.25

            +

            pressure["LIQUIDITY_SCORE"]

            * 0.20

            +

            pressure["TOTAL_SCORE"]

            * 0.20

        ).round(2)

        # =====================================================
        # NET PRESSURE
        # =====================================================

        pressure["NET_PRESSURE"] = (

            pressure["PUT_PRESSURE"]

            -

            pressure["CALL_PRESSURE"]

        ).round(2)

        # =====================================================
        # TOTAL PRESSURE
        # =====================================================

        pressure["TOTAL_PRESSURE"] = (

            pressure["PUT_PRESSURE"]

            +

            pressure["CALL_PRESSURE"]

        ).round(2)

        # =====================================================
        # PRESSURE RATIO
        # =====================================================

        pressure["PRESSURE_RATIO"] = np.where(

            pressure["CALL_PRESSURE"] > 0,

            pressure["PUT_PRESSURE"]

            /

            pressure["CALL_PRESSURE"],

            0,

        ).round(3)

        # =====================================================
        # SUPPORT PRESSURE
        # =====================================================

        pressure["SUPPORT_PRESSURE"] = (

            pressure["PUT_PRESSURE"]

            *

            pressure["SUPPORT_SCORE"]

            / 100

        ).round(2)

        # =====================================================
        # RESISTANCE PRESSURE
        # =====================================================

        pressure["RESISTANCE_PRESSURE"] = (

            pressure["CALL_PRESSURE"]

            *

            pressure["RESISTANCE_SCORE"]

            / 100

        ).round(2)

        # =====================================================
        # Continue in Part 3
        # =====================================================
        # =====================================================
        # PRESSURE BIAS
        # =====================================================

        pressure["PRESSURE_BIAS"] = np.where(

            pressure["NET_PRESSURE"] > 0,

            "BULLISH",

            np.where(

                pressure["NET_PRESSURE"] < 0,

                "BEARISH",

                "NEUTRAL",

            ),

        )

        # =====================================================
        # PRESSURE STRENGTH
        # =====================================================

        pressure["PRESSURE_STRENGTH"] = (

            pressure["NET_PRESSURE"]

            .abs()

        ).round(2)

        # =====================================================
        # PRESSURE CONFIDENCE
        # =====================================================

        pressure["PRESSURE_CONFIDENCE"] = (

            pressure["TOTAL_SCORE"]

            * 0.40

            +

            pressure["LIQUIDITY_SCORE"]

            * 0.20

            +

            pressure["TOTAL_OI_SCORE"]

            * 0.20

            +

            pressure["PCR_SCORE"]

            * 0.20

        ).round(2)

        pressure["PRESSURE_CONFIDENCE"] = (

            pressure["PRESSURE_CONFIDENCE"]

            .clip(

                lower=0,

                upper=100,

            )

        )

        # =====================================================
        # DOMINANT PRESSURE
        # =====================================================

        pressure["DOMINANT_PRESSURE"] = np.where(

            pressure["PUT_PRESSURE"] >

            pressure["CALL_PRESSURE"],

            "PUT",

            np.where(

                pressure["CALL_PRESSURE"] >

                pressure["PUT_PRESSURE"],

                "CALL",

                "BALANCED",

            ),

        )

        # =====================================================
        # MARKET PRESSURE SCORE
        # =====================================================

        pressure["MARKET_PRESSURE_SCORE"] = (

            pressure["PRESSURE_CONFIDENCE"]

            *

            pressure["PRESSURE_RATIO"]

        ).clip(

            lower=0,

            upper=100,

        ).round(2)
        # Backward-compatible alias
        pressure["PRESSURE_SCORE"] = pressure["MARKET_PRESSURE_SCORE"]
        # =====================================================
        # PRESSURE SIGNAL
        # =====================================================

        signal = []

        for _, row in pressure.iterrows():

            if (

                row["PRESSURE_BIAS"] == "BULLISH"

                and

                row["PRESSURE_CONFIDENCE"] >= 70

            ):

                signal.append("STRONG_BUY")

            elif (

                row["PRESSURE_BIAS"] == "BEARISH"

                and

                row["PRESSURE_CONFIDENCE"] >= 70

            ):

                signal.append("STRONG_SELL")

            elif row["PRESSURE_BIAS"] == "BULLISH":

                signal.append("BUY")

            elif row["PRESSURE_BIAS"] == "BEARISH":

                signal.append("SELL")

            else:

                signal.append("NEUTRAL")

        pressure["PRESSURE_SIGNAL"] = signal

        # =====================================================
        # Continue in Part 4
        # =====================================================
        # =====================================================
        # STRONG SUPPORT
        # =====================================================

        pressure["STRONG_SUPPORT"] = np.where(

            (pressure["SUPPORT_PRESSURE"] >= pressure["SUPPORT_PRESSURE"].quantile(0.90))

            &

            (pressure["PUT_PRESSURE"] > pressure["CALL_PRESSURE"]),

            "YES",

            "NO",

        )

        # =====================================================
        # STRONG RESISTANCE
        # =====================================================

        pressure["STRONG_RESISTANCE"] = np.where(

            (pressure["RESISTANCE_PRESSURE"] >= pressure["RESISTANCE_PRESSURE"].quantile(0.90))

            &

            (pressure["CALL_PRESSURE"] > pressure["PUT_PRESSURE"]),

            "YES",

            "NO",

        )

        # =====================================================
        # PRESSURE RANK
        # =====================================================

        pressure["PRESSURE_RANK"] = (

            pressure["MARKET_PRESSURE_SCORE"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        # =====================================================
        # COLUMN ORDER
        # =====================================================

        preferred = [

            # BASIC

            "TRADE_DATE",

            "SYMBOL",

            "STRIKE_PRICE",

            "ATM",

            "STRIKE_INTERVAL",

            "ATM_LEVEL",

            "ZONE",

            # PRESSURE

            "CALL_PRESSURE",

            "PUT_PRESSURE",

            "NET_PRESSURE",

            "TOTAL_PRESSURE",

            "PRESSURE_RATIO",

            "SUPPORT_PRESSURE",

            "RESISTANCE_PRESSURE",

            "PRESSURE_BIAS",

            "PRESSURE_STRENGTH",

            "PRESSURE_CONFIDENCE",

            "DOMINANT_PRESSURE",

            "PRESSURE_SCORE",
            
            "MARKET_PRESSURE_SCORE",

            "PRESSURE_SIGNAL",

            "STRONG_SUPPORT",

            "STRONG_RESISTANCE",

            "PRESSURE_RANK",

        ]

        existing = [

            c

            for c in preferred

            if c in pressure.columns

        ]

        remaining = [

            c

            for c in pressure.columns

            if c not in existing

        ]

        pressure = pressure[

            existing +

            remaining

        ]

        # =====================================================
        # SORT
        # =====================================================

        pressure = pressure.sort_values(

            "STRIKE_PRICE"

        )

        pressure.reset_index(

            drop=True,

            inplace=True,

        )

        # =====================================================
        # CLEANUP
        # =====================================================

        pressure.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        pressure.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # RETURN
        # =====================================================

        return pressure