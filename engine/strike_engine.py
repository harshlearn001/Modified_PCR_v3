#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : strike_engine.py
Version : 3.0.0

Purpose
-------
Creates one row per strike by combining
CALL and PUT option information.

Output

    • CALL OI
    • PUT OI
    • TOTAL OI

    • CALL Volume
    • PUT Volume

    • CALL Premium
    • PUT Premium

    • CALL Liquidity
    • PUT Liquidity

    • PCR

    • Net OI

    • Dominant Side

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class StrikeEngine:
    """
    Strike Aggregation Engine

    Converts

        2 option rows

            CALL
            PUT

    into

        1 strike row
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

    ) -> pd.DataFrame:

        if feature_df.empty:

            return pd.DataFrame()

        df = feature_df.copy()

        # =====================================================
        # SPLIT CALL / PUT
        # =====================================================

        call_df = (

            df[

                df["OPT_TYPE"].isin(

                    ["CE", "CALL"]

                )

            ]

            .copy()

            .reset_index(drop=True)

        )

        put_df = (

            df[

                df["OPT_TYPE"].isin(

                    ["PE", "PUT"]

                )

            ]

            .copy()

            .reset_index(drop=True)

        )

        # =====================================================
        # RENAME CALL COLUMNS
        # =====================================================

        call_df = call_df.rename(

            columns={

                "OPEN_INT": "CALL_OI",

                "PREV_OI": "CALL_PREV_OI",

                "OI_CHANGE": "CALL_OI_CHANGE",

                "OI_CHANGE_PCT": "CALL_OI_CHANGE_PCT",

                "PREMIUM": "CALL_PREMIUM",

                "TRD_QTY": "CALL_VOLUME",

                "LIQUIDITY": "CALL_LIQUIDITY",

                "NOTIONAL": "CALL_NOTIONAL",

                "TIME_VALUE": "CALL_TIME_VALUE",

                "INTRINSIC": "CALL_INTRINSIC",

                "ACTIVITY_SCORE": "CALL_ACTIVITY",

            }

        )

        # =====================================================
        # RENAME PUT COLUMNS
        # =====================================================

        put_df = put_df.rename(

            columns={

                "OPEN_INT": "PUT_OI",

                "PREV_OI": "PUT_PREV_OI",

                "OI_CHANGE": "PUT_OI_CHANGE",

                "OI_CHANGE_PCT": "PUT_OI_CHANGE_PCT",

                "PREMIUM": "PUT_PREMIUM",

                "TRD_QTY": "PUT_VOLUME",

                "LIQUIDITY": "PUT_LIQUIDITY",

                "NOTIONAL": "PUT_NOTIONAL",

                "TIME_VALUE": "PUT_TIME_VALUE",

                "INTRINSIC": "PUT_INTRINSIC",

                "ACTIVITY_SCORE": "PUT_ACTIVITY",

            }

        )

        # =====================================================
        # Continue in Part 2
        # =====================================================
        # =====================================================
        # MERGE CALL + PUT
        # =====================================================

        merge_keys = [

            "TRADE_DATE",

            "SYMBOL",

            "STRIKE_PRICE",

            "ATM",

            "STRIKE_INTERVAL",

            "ATM_LEVEL",

            "ZONE",

        ]

        keep_call = merge_keys + [

            "CALL_OI",
            "CALL_PREV_OI",
            "CALL_OI_CHANGE",
            "CALL_OI_CHANGE_PCT",
            "CALL_VOLUME",
            "CALL_PREMIUM",
            "CALL_TIME_VALUE",
            "CALL_INTRINSIC",
            "CALL_LIQUIDITY",
            "CALL_NOTIONAL",
            "CALL_ACTIVITY",

            "WRITER_SCORE",
            "BUYER_SCORE",

            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

        ]

        keep_put = merge_keys + [

            "PUT_OI",
            "PUT_PREV_OI",
            "PUT_OI_CHANGE",
            "PUT_OI_CHANGE_PCT",
            "PUT_VOLUME",
            "PUT_PREMIUM",
            "PUT_TIME_VALUE",
            "PUT_INTRINSIC",
            "PUT_LIQUIDITY",
            "PUT_NOTIONAL",
            "PUT_ACTIVITY",

        ]

        strike = call_df[keep_call].merge(

            put_df[keep_put],

            on=merge_keys,

            how="outer",

        )

        # =====================================================
        # FILL NULLS
        # =====================================================

        strike = strike.fillna(0)

        # =====================================================
        # TOTAL OI
        # =====================================================

        strike["TOTAL_OI"] = (

            strike["CALL_OI"]

            +

            strike["PUT_OI"]

        )

        # =====================================================
        # TOTAL VOLUME
        # =====================================================

        strike["TOTAL_VOLUME"] = (

            strike["CALL_VOLUME"]

            +

            strike["PUT_VOLUME"]

        )

        # =====================================================
        # TOTAL PREMIUM
        # =====================================================

        strike["TOTAL_PREMIUM"] = (

            strike["CALL_PREMIUM"]

            +

            strike["PUT_PREMIUM"]

        )

        # =====================================================
        # TOTAL LIQUIDITY
        # =====================================================

        strike["TOTAL_LIQUIDITY"] = (

            strike["CALL_LIQUIDITY"]

            +

            strike["PUT_LIQUIDITY"]

        )

        # =====================================================
        # TOTAL NOTIONAL
        # =====================================================

        strike["TOTAL_NOTIONAL"] = (

            strike["CALL_NOTIONAL"]

            +

            strike["PUT_NOTIONAL"]

        )

        # =====================================================
        # NET VALUES
        # =====================================================

        strike["NET_OI"] = (

            strike["PUT_OI"]

            -

            strike["CALL_OI"]

        )

        strike["NET_VOLUME"] = (

            strike["PUT_VOLUME"]

            -

            strike["CALL_VOLUME"]

        )

        strike["NET_PREMIUM"] = (

            strike["PUT_PREMIUM"]

            -

            strike["CALL_PREMIUM"]

        )

        strike["NET_LIQUIDITY"] = (

            strike["PUT_LIQUIDITY"]

            -

            strike["CALL_LIQUIDITY"]

        )

        # =====================================================
        # Continue in Part 3
        # =====================================================
        # =====================================================
        # PCR
        # =====================================================

        strike["PCR_OI"] = np.where(

            strike["CALL_OI"] > 0,

            strike["PUT_OI"] / strike["CALL_OI"],

            0,

        ).round(3)

        strike["PCR_VOLUME"] = np.where(

            strike["CALL_VOLUME"] > 0,

            strike["PUT_VOLUME"] / strike["CALL_VOLUME"],

            0,

        ).round(3)

        strike["PCR_PREMIUM"] = np.where(

            strike["CALL_PREMIUM"] > 0,

            strike["PUT_PREMIUM"] / strike["CALL_PREMIUM"],

            0,

        ).round(3)

        strike["PCR_LIQUIDITY"] = np.where(

            strike["CALL_LIQUIDITY"] > 0,

            strike["PUT_LIQUIDITY"] / strike["CALL_LIQUIDITY"],

            0,

        ).round(3)

        # =====================================================
        # OI SHARE
        # =====================================================

        total_market_oi = strike["TOTAL_OI"].sum()

        strike["OI_SHARE"] = np.where(

            total_market_oi > 0,

            strike["TOTAL_OI"] / total_market_oi * 100,

            0,

        ).round(2)

        # =====================================================
        # DOMINANT SIDE
        # =====================================================

        strike["DOMINANT_SIDE"] = np.where(

            strike["PUT_OI"] > strike["CALL_OI"],

            "PUT",

            np.where(

                strike["CALL_OI"] > strike["PUT_OI"],

                "CALL",

                "BALANCED",

            ),

        )

        # =====================================================
        # DOMINANT WRITER
        # =====================================================

        strike["DOMINANT_WRITER"] = np.where(

            strike["PUT_ACTIVITY"] > strike["CALL_ACTIVITY"],

            "PUT_WRITER",

            np.where(

                strike["CALL_ACTIVITY"] > strike["PUT_ACTIVITY"],

                "CALL_WRITER",

                "BALANCED",

            ),

        )

        # =====================================================
        # SUPPORT SCORE
        # =====================================================

        strike["SUPPORT_SCORE"] = (

            strike["PUT_OI"] * 0.40 +

            strike["PUT_ACTIVITY"] * 0.30 +

            strike["PUT_LIQUIDITY"] * 0.20 +

            strike["PUT_VOLUME"] * 0.10

        )

        # =====================================================
        # RESISTANCE SCORE
        # =====================================================

        strike["RESISTANCE_SCORE"] = (

            strike["CALL_OI"] * 0.40 +

            strike["CALL_ACTIVITY"] * 0.30 +

            strike["CALL_LIQUIDITY"] * 0.20 +

            strike["CALL_VOLUME"] * 0.10

        )

        # =====================================================
        # Continue in Part 4
        # =====================================================
        # =====================================================
        # RANKING
        # =====================================================

        strike["OI_RANK"] = (

            strike["TOTAL_OI"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        strike["VOLUME_RANK"] = (

            strike["TOTAL_VOLUME"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        strike["LIQUIDITY_RANK"] = (

            strike["TOTAL_LIQUIDITY"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        strike["PREMIUM_RANK"] = (

            strike["TOTAL_PREMIUM"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        # =====================================================
        # SORT
        # =====================================================

        strike = strike.sort_values(

            "STRIKE_PRICE"

        )

        strike.reset_index(

            drop=True,

            inplace=True,

        )

        # =====================================================
        # COLUMN ORDER
        # =====================================================

        preferred = [

            "TRADE_DATE",
            "SYMBOL",

            "STRIKE_PRICE",

            "ATM",
            "STRIKE_INTERVAL",

            "ATM_LEVEL",
            "ZONE",

            "CALL_OI",
            "PUT_OI",
            "TOTAL_OI",

            "CALL_PREV_OI",
            "PUT_PREV_OI",

            "CALL_OI_CHANGE",
            "PUT_OI_CHANGE",

            "CALL_VOLUME",
            "PUT_VOLUME",
            "TOTAL_VOLUME",

            "CALL_PREMIUM",
            "PUT_PREMIUM",
            "TOTAL_PREMIUM",

            "CALL_TIME_VALUE",
            "PUT_TIME_VALUE",

            "CALL_INTRINSIC",
            "PUT_INTRINSIC",

            "CALL_LIQUIDITY",
            "PUT_LIQUIDITY",
            "TOTAL_LIQUIDITY",

            "CALL_NOTIONAL",
            "PUT_NOTIONAL",
            "TOTAL_NOTIONAL",

            "NET_OI",
            "NET_VOLUME",
            "NET_PREMIUM",
            "NET_LIQUIDITY",

            "PCR_OI",
            "PCR_VOLUME",
            "PCR_PREMIUM",
            "PCR_LIQUIDITY",

            "OI_SHARE",

            "OI_RANK",
            "VOLUME_RANK",
            "LIQUIDITY_RANK",
            "PREMIUM_RANK",

            "SUPPORT_SCORE",
            "RESISTANCE_SCORE",

            "WRITER_SCORE",
            "BUYER_SCORE",

            "DOMINANT_SIDE",
            "DOMINANT_WRITER",

            "CALL_OI_CHANGE_PCT",
            "CALL_ACTIVITY",

            "PUT_OI_CHANGE_PCT",
            "PUT_ACTIVITY",

            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

        ]

        existing = [

            c

            for c in preferred

            if c in strike.columns

        ]

        remaining = [

            c

            for c in strike.columns

            if c not in existing

        ]

        strike = strike[

            existing +

            remaining

        ]

        # =====================================================
        # CLEANUP
        # =====================================================

        strike.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

            inplace=True,

        )

        strike.fillna(

            0,

            inplace=True,

        )

        # =====================================================
        # RETURN
        # =====================================================

        return strike