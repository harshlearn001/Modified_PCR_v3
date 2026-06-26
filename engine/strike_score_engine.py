#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : strike_score_engine.py
Version : 3.0.0

Purpose
-------
Scores every strike using the aggregated
StrikeEngine output.

This engine DOES NOT aggregate data.

It only converts quantitative values into
normalized scores.

Output

    • CALL_OI_SCORE
    • PUT_OI_SCORE
    • TOTAL_OI_SCORE

    • PCR_SCORE

    • LIQUIDITY_SCORE

    • PREMIUM_SCORE

    • VOLUME_SCORE

    • DISTANCE_SCORE

    • SUPPORT_SCORE_FINAL

    • RESISTANCE_SCORE_FINAL

    • DOMINANCE_SCORE

    • BALANCE_SCORE

    • TOTAL_SCORE

    • SCORE_RANK

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class StrikeScoreEngine:
    """
    Strike Score Engine

    Receives StrikeEngine output and assigns
    normalized scores.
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
    # NORMALIZE SCORE
    # ==========================================================

    @staticmethod
    def normalize(series: pd.Series) -> pd.Series:

        maximum = series.max()

        if maximum <= 0:

            return pd.Series(

                np.zeros(

                    len(series)

                ),

                index=series.index,

            )

        return (

            series

            /

            maximum

            *

            100

        ).round(2)

    # ==========================================================
    # BUILD
    # ==========================================================

    def build(

        self,

        strike_df: pd.DataFrame,

    ) -> pd.DataFrame:

        if strike_df.empty:

            return pd.DataFrame()

        strike = strike_df.copy()

        # ------------------------------------------------------
        # REQUIRED COLUMNS
        # ------------------------------------------------------

        required = [

            "CALL_OI",

            "PUT_OI",

            "TOTAL_OI",

            "CALL_VOLUME",

            "PUT_VOLUME",

            "TOTAL_VOLUME",

            "CALL_PREMIUM",

            "PUT_PREMIUM",

            "TOTAL_PREMIUM",

            "CALL_LIQUIDITY",

            "PUT_LIQUIDITY",

            "TOTAL_LIQUIDITY",

            "PCR_OI",

            "SUPPORT_SCORE",

            "RESISTANCE_SCORE",

            "ATM_LEVEL",

        ]

        missing = [

            c

            for c in required

            if c not in strike.columns

        ]

        if missing:

            raise ValueError(

                "StrikeScoreEngine missing columns:\n"

                +

                "\n".join(

                    missing

                )

            )

        # ------------------------------------------------------
        # Continue in Part 2
        # ------------------------------------------------------
        # ======================================================
        # OI SCORES
        # ======================================================

        strike["CALL_OI_SCORE"] = self.normalize(

            strike["CALL_OI"]

        )

        strike["PUT_OI_SCORE"] = self.normalize(

            strike["PUT_OI"]

        )

        strike["TOTAL_OI_SCORE"] = self.normalize(

            strike["TOTAL_OI"]

        )

        # ======================================================
        # VOLUME SCORE
        # ======================================================

        strike["VOLUME_SCORE"] = self.normalize(

            strike["TOTAL_VOLUME"]

        )

        # ======================================================
        # PREMIUM SCORE
        # ======================================================

        strike["PREMIUM_SCORE"] = self.normalize(

            strike["TOTAL_PREMIUM"]

        )

        # ======================================================
        # LIQUIDITY SCORE
        # ======================================================

        strike["LIQUIDITY_SCORE"] = self.normalize(

            strike["TOTAL_LIQUIDITY"]

        )

        # ======================================================
        # PCR SCORE
        # ======================================================

        strike["PCR_SCORE"] = (

            100

            -

            (

                strike["PCR_OI"]

                -

                1.0

            ).abs()

            * 100

        )

        strike["PCR_SCORE"] = (

            strike["PCR_SCORE"]

            .clip(

                lower=0,

                upper=100,

            )

            .round(2)

        )

        # ======================================================
        # DISTANCE SCORE
        # ======================================================

        max_distance = (

            strike["ATM_LEVEL"]

            .abs()

            .max()

        )

        if max_distance == 0:

            strike["DISTANCE_SCORE"] = 100.0

        else:

            strike["DISTANCE_SCORE"] = (

                100

                -

                (

                    strike["ATM_LEVEL"]

                    .abs()

                    /

                    max_distance

                    * 100

                )

            ).round(2)

        # ------------------------------------------------------
        # Continue in Part 3
        # ------------------------------------------------------
        # ======================================================
        # SUPPORT SCORE FINAL
        # ======================================================

        strike["SUPPORT_SCORE_FINAL"] = self.normalize(

            strike["SUPPORT_SCORE"]

        )

        # ======================================================
        # RESISTANCE SCORE FINAL
        # ======================================================

        strike["RESISTANCE_SCORE_FINAL"] = self.normalize(

            strike["RESISTANCE_SCORE"]

        )

        # ======================================================
        # DOMINANCE SCORE
        # ======================================================

        strike["DOMINANCE_SCORE"] = (

            strike["CALL_OI_SCORE"]

            -

            strike["PUT_OI_SCORE"]

        ).abs()

        strike["DOMINANCE_SCORE"] = (

            100

            -

            strike["DOMINANCE_SCORE"]

        ).clip(

            lower=0,

            upper=100,

        ).round(2)

        # ======================================================
        # BALANCE SCORE
        # ======================================================

        strike["BALANCE_SCORE"] = (

            100

            -

            (

                strike["PCR_OI"]

                -

                1

            ).abs()

            * 100

        )

        strike["BALANCE_SCORE"] = (

            strike["BALANCE_SCORE"]

            .clip(

                lower=0,

                upper=100,

            )

            .round(2)

        )

        # ======================================================
        # TOTAL SCORE
        # ======================================================

        strike["TOTAL_SCORE"] = (

            strike["TOTAL_OI_SCORE"]      * 0.25 +

            strike["LIQUIDITY_SCORE"]     * 0.20 +

            strike["VOLUME_SCORE"]        * 0.15 +

            strike["PREMIUM_SCORE"]       * 0.10 +

            strike["PCR_SCORE"]           * 0.10 +

            strike["DISTANCE_SCORE"]      * 0.10 +

            strike["BALANCE_SCORE"]       * 0.05 +

            strike["DOMINANCE_SCORE"]     * 0.05

        ).round(2)

        # ------------------------------------------------------
        # Continue in Part 4
        # ------------------------------------------------------
        # ======================================================
        # SCORE RANK
        # ======================================================

        strike["SCORE_RANK"] = (

            strike["TOTAL_SCORE"]

            .rank(

                ascending=False,

                method="dense",

            )

            .astype(int)

        )

        # ======================================================
        # SORT
        # ======================================================

        strike = strike.sort_values(

            [

                "STRIKE_PRICE"

            ]

        )

        strike.reset_index(

            drop=True,

            inplace=True,

        )

        # ======================================================
        # COLUMN ORDER
        # ======================================================

        preferred = [

            # BASIC

            "TRADE_DATE",

            "SYMBOL",

            "STRIKE_PRICE",

            "ATM",

            "STRIKE_INTERVAL",

            "ATM_LEVEL",

            "ZONE",

            "DOMINANT_SIDE",

            # OI

            "CALL_OI",

            "PUT_OI",

            "TOTAL_OI",

            "PCR_OI",

            # VOLUME

            "CALL_VOLUME",

            "PUT_VOLUME",

            "TOTAL_VOLUME",

            # PREMIUM

            "CALL_PREMIUM",

            "PUT_PREMIUM",

            "TOTAL_PREMIUM",

            # LIQUIDITY

            "CALL_LIQUIDITY",

            "PUT_LIQUIDITY",

            "TOTAL_LIQUIDITY",

            # SUPPORT / RESISTANCE

            "SUPPORT_SCORE",

            "RESISTANCE_SCORE",

            # SCORES

            "CALL_OI_SCORE",

            "PUT_OI_SCORE",

            "TOTAL_OI_SCORE",

            "PCR_SCORE",

            "LIQUIDITY_SCORE",

            "PREMIUM_SCORE",

            "VOLUME_SCORE",

            "DISTANCE_SCORE",

            "SUPPORT_SCORE_FINAL",

            "RESISTANCE_SCORE_FINAL",

            "DOMINANCE_SCORE",

            "BALANCE_SCORE",

            "TOTAL_SCORE",

            "SCORE_RANK",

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

        # ======================================================
        # CLEANUP
        # ======================================================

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

        # ======================================================
        # RETURN
        # ======================================================

        return strike