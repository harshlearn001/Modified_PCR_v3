#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : oi_engine.py
Version : 3.0.0

Purpose
-------
Compares Previous Day vs Current Day Option Chain
and creates Open Interest analytics.

Output

    • Previous OI
    • OI Change
    • OI Change %
    • Price Change
    • Price Change %
    • OI Direction
    • Price Direction
    • Position Type
    • OI Strength
    • Activity Score

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class OIEngine:
    """
    Open Interest Analytics Engine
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

        previous_df: pd.DataFrame,

        current_df: pd.DataFrame,

    ) -> pd.DataFrame:

        previous = previous_df.copy()

        current = current_df.copy()

        # ------------------------------------------------------
        # MERGE PREVIOUS OI
        # ------------------------------------------------------

        merge_cols = [

            "STRIKE_PRICE",

            "OPT_TYPE",

        ]

        prev = previous[

            merge_cols +

            [

                "OPEN_INT",

                "PREMIUM",

            ]

        ].copy()

        prev.rename(

            columns={

                "OPEN_INT": "PREV_OI",

                "PREMIUM": "PREV_PREMIUM",

            },

            inplace=True,

        )

        df = current.merge(

            prev,

            on=merge_cols,

            how="left",

        )

        df["PREV_OI"] = (

            df["PREV_OI"]

            .fillna(0)

        )

        df["PREV_PREMIUM"] = (

            df["PREV_PREMIUM"]

            .fillna(0)

        )

        # ------------------------------------------------------
        # Continue in Part 2
        # ------------------------------------------------------
        # ------------------------------------------------------
        # OI CHANGE
        # ------------------------------------------------------

        df["OI_CHANGE"] = (

            df["OPEN_INT"]

            -

            df["PREV_OI"]

        )

        # ------------------------------------------------------
        # OI CHANGE %
        # ------------------------------------------------------

        df["OI_CHANGE_PCT"] = np.where(

            df["PREV_OI"] > 0,

            (

                df["OI_CHANGE"]

                /

                df["PREV_OI"]

            )

            * 100,

            0,

        ).round(2)

        # ------------------------------------------------------
        # PREMIUM CHANGE
        # ------------------------------------------------------

        df["PREMIUM_CHANGE"] = (

            df["PREMIUM"]

            -

            df["PREV_PREMIUM"]

        )

        # ------------------------------------------------------
        # PREMIUM CHANGE %
        # ------------------------------------------------------

        df["PREMIUM_CHANGE_PCT"] = np.where(

            df["PREV_PREMIUM"] > 0,

            (

                df["PREMIUM_CHANGE"]

                /

                df["PREV_PREMIUM"]

            )

            * 100,

            0,

        ).round(2)

        # ------------------------------------------------------
        # PRICE DIRECTION
        # ------------------------------------------------------

        df["PRICE_DIRECTION"] = np.where(

            df["PREMIUM_CHANGE"] > 0,

            "UP",

            np.where(

                df["PREMIUM_CHANGE"] < 0,

                "DOWN",

                "FLAT",

            ),

        )

        # ------------------------------------------------------
        # OI DIRECTION
        # ------------------------------------------------------

        df["OI_DIRECTION"] = np.where(

            df["OI_CHANGE"] > 0,

            "UP",

            np.where(

                df["OI_CHANGE"] < 0,

                "DOWN",

                "FLAT",

            ),

        )

        # ------------------------------------------------------
        # Continue in Part 3
        # ------------------------------------------------------
        # ------------------------------------------------------
        # POSITION TYPE
        # ------------------------------------------------------

        conditions = [

            (
                (df["OI_CHANGE"] > 0)
                &
                (df["PREMIUM_CHANGE"] > 0)
            ),

            (
                (df["OI_CHANGE"] > 0)
                &
                (df["PREMIUM_CHANGE"] < 0)
            ),

            (
                (df["OI_CHANGE"] < 0)
                &
                (df["PREMIUM_CHANGE"] < 0)
            ),

            (
                (df["OI_CHANGE"] < 0)
                &
                (df["PREMIUM_CHANGE"] > 0)
            ),

        ]

        choices = [

            "LONG_BUILDUP",

            "SHORT_BUILDUP",

            "LONG_UNWINDING",

            "SHORT_COVERING",

        ]

        df["POSITION_TYPE"] = np.select(

            conditions,

            choices,

            default="NEUTRAL",

        )

        # ------------------------------------------------------
        # OI STRENGTH
        # ------------------------------------------------------

        df["OI_STRENGTH"] = (

            df["OI_CHANGE_PCT"]

            .abs()

        ).round(2)

        # ------------------------------------------------------
        # PREMIUM STRENGTH
        # ------------------------------------------------------

        df["PREMIUM_STRENGTH"] = (

            df["PREMIUM_CHANGE_PCT"]

            .abs()

        ).round(2)

        # ------------------------------------------------------
        # ACTIVITY SCORE
        # ------------------------------------------------------

        df["ACTIVITY_SCORE"] = (

            df["OI_STRENGTH"]

            +

            df["PREMIUM_STRENGTH"]

        ) / 2

        df["ACTIVITY_SCORE"] = (

            df["ACTIVITY_SCORE"]

            .round(2)

        )

        # ------------------------------------------------------
        # HIGH ACTIVITY
        # ------------------------------------------------------

        df["HIGH_ACTIVITY"] = np.where(

            df["ACTIVITY_SCORE"] >= 25,

            "YES",

            "NO",

        )

        # ------------------------------------------------------
        # Continue in Part 4
        # ------------------------------------------------------
        # ------------------------------------------------------
        # SORT
        # ------------------------------------------------------

        sort_cols = []

        if "STRIKE_PRICE" in df.columns:

            sort_cols.append("STRIKE_PRICE")

        if "OPT_TYPE" in df.columns:

            sort_cols.append("OPT_TYPE")

        if sort_cols:

            df = df.sort_values(

                by=sort_cols,

                ascending=True,

            )

        df.reset_index(

            drop=True,

            inplace=True,

        )

        # ------------------------------------------------------
        # COLUMN ORDER
        # ------------------------------------------------------

        preferred_columns = [

            # BASIC

            "TRADE_DATE",
            "SYMBOL",
            "EXP_DATE",

            "STRIKE_PRICE",
            "OPT_TYPE",
            "SIDE",

            "ATM",
            "STRIKE_INTERVAL",
            "ATM_LEVEL",
            "ZONE",

            "DISTANCE",
            "ABS_DISTANCE",
            "MONEYNESS",

            # OI

            "OPEN_INT",
            "PREV_OI",
            "OI_CHANGE",
            "OI_CHANGE_PCT",
            "OI_DIRECTION",

            # PREMIUM

            "PREMIUM",
            "PREV_PREMIUM",
            "PREMIUM_CHANGE",
            "PREMIUM_CHANGE_PCT",
            "PRICE_DIRECTION",

            # ANALYSIS

            "POSITION_TYPE",
            "OI_STRENGTH",
            "PREMIUM_STRENGTH",
            "ACTIVITY_SCORE",
            "HIGH_ACTIVITY",

            # MARKET

            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

            # FEATURES

            "INTRINSIC",
            "TIME_VALUE",
            "TIME_VALUE_RATIO",

            "LIQUIDITY",
            "NOTIONAL",
            "TRADE_ACTIVITY",

            "TRD_QTY",
            "NO_OF_CONT",
            "NO_OF_TRADE",

            "STRIKE_ORDER",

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

        # ------------------------------------------------------
        # CLEANUP
        # ------------------------------------------------------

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

        # ------------------------------------------------------
        # RETURN
        # ------------------------------------------------------

        return df