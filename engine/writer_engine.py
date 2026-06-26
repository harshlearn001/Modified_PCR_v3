#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : writer_engine.py
Version : 3.0.0

Purpose
-------
Analyzes Option Writer and Buyer activity from
Open Interest and Premium movement.

Output

    • Writer Signal
    • Buyer Signal
    • Writer Score
    • Buyer Score
    • Call Writer Score
    • Put Writer Score
    • Call Buyer Score
    • Put Buyer Score
    • Signal Strength
    • Confidence Score
    • High Conviction
    • Writer Bias
    • Writer Activity

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class WriterEngine:
    """
    Option Writer Analytics Engine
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

        df = feature_df.copy()

        # ------------------------------------------------------
        # REQUIRED COLUMNS
        # ------------------------------------------------------

        required = [

            "OPT_TYPE",

            "SIDE",

            "POSITION_TYPE",

            "OI_CHANGE",

            "OI_CHANGE_PCT",

            "PREMIUM_CHANGE",

            "PREMIUM_CHANGE_PCT",

            "ACTIVITY_SCORE",

        ]

        missing = [

            c

            for c in required

            if c not in df.columns

        ]

        if missing:

            raise ValueError(

                "WriterEngine missing columns:\n"

                + "\n".join(missing)

            )

        # ------------------------------------------------------
        # Continue in Part 2
        # ------------------------------------------------------
        # ------------------------------------------------------
        # WRITER SIGNAL
        # ------------------------------------------------------

        df["WRITER_SIGNAL"] = "NEUTRAL"

        # CALL WRITING
        df.loc[
            (df["OPT_TYPE"].isin(["CE", "CALL"])) &
            (df["POSITION_TYPE"] == "SHORT_BUILDUP"),
            "WRITER_SIGNAL"
        ] = "CALL_WRITING"

        # PUT WRITING
        df.loc[
            (df["OPT_TYPE"].isin(["PE", "PUT"])) &
            (df["POSITION_TYPE"] == "SHORT_BUILDUP"),
            "WRITER_SIGNAL"
        ] = "PUT_WRITING"

        # CALL UNWINDING
        df.loc[
            (df["OPT_TYPE"].isin(["CE", "CALL"])) &
            (df["POSITION_TYPE"] == "SHORT_COVERING"),
            "WRITER_SIGNAL"
        ] = "CALL_UNWINDING"

        # PUT UNWINDING
        df.loc[
            (df["OPT_TYPE"].isin(["PE", "PUT"])) &
            (df["POSITION_TYPE"] == "SHORT_COVERING"),
            "WRITER_SIGNAL"
        ] = "PUT_UNWINDING"

        # ------------------------------------------------------
        # BUYER SIGNAL
        # ------------------------------------------------------

        df["BUYER_SIGNAL"] = "NEUTRAL"

        # CALL BUYING
        df.loc[
            (df["OPT_TYPE"].isin(["CE", "CALL"])) &
            (df["POSITION_TYPE"] == "LONG_BUILDUP"),
            "BUYER_SIGNAL"
        ] = "CALL_BUYING"

        # PUT BUYING
        df.loc[
            (df["OPT_TYPE"].isin(["PE", "PUT"])) &
            (df["POSITION_TYPE"] == "LONG_BUILDUP"),
            "BUYER_SIGNAL"
        ] = "PUT_BUYING"

        # CALL EXIT
        df.loc[
            (df["OPT_TYPE"].isin(["CE", "CALL"])) &
            (df["POSITION_TYPE"] == "LONG_UNWINDING"),
            "BUYER_SIGNAL"
        ] = "CALL_EXIT"

        # PUT EXIT
        df.loc[
            (df["OPT_TYPE"].isin(["PE", "PUT"])) &
            (df["POSITION_TYPE"] == "LONG_UNWINDING"),
            "BUYER_SIGNAL"
        ] = "PUT_EXIT"

        # ------------------------------------------------------
        # WRITER ACTIVITY
        # ------------------------------------------------------

        df["WRITER_ACTIVITY"] = np.where(

            df["WRITER_SIGNAL"] != "NEUTRAL",

            "ACTIVE",

            "INACTIVE",

        )

        # ------------------------------------------------------
        # Continue in Part 3
        # ------------------------------------------------------   
        # ------------------------------------------------------
        # WRITER SCORE
        # ------------------------------------------------------

        df["WRITER_SCORE"] = np.where(

            df["WRITER_SIGNAL"] != "NEUTRAL",

            df["ACTIVITY_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # BUYER SCORE
        # ------------------------------------------------------

        df["BUYER_SCORE"] = np.where(

            df["BUYER_SIGNAL"] != "NEUTRAL",

            df["ACTIVITY_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # CALL WRITER SCORE
        # ------------------------------------------------------

        df["CALL_WRITER_SCORE"] = np.where(

            df["WRITER_SIGNAL"] == "CALL_WRITING",

            df["WRITER_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # PUT WRITER SCORE
        # ------------------------------------------------------

        df["PUT_WRITER_SCORE"] = np.where(

            df["WRITER_SIGNAL"] == "PUT_WRITING",

            df["WRITER_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # CALL BUYER SCORE
        # ------------------------------------------------------

        df["CALL_BUYER_SCORE"] = np.where(

            df["BUYER_SIGNAL"] == "CALL_BUYING",

            df["BUYER_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # PUT BUYER SCORE
        # ------------------------------------------------------

        df["PUT_BUYER_SCORE"] = np.where(

            df["BUYER_SIGNAL"] == "PUT_BUYING",

            df["BUYER_SCORE"],

            0.0,

        ).round(2)

        # ------------------------------------------------------
        # SIGNAL STRENGTH
        # ------------------------------------------------------

        df["SIGNAL_STRENGTH"] = np.maximum(

            df["WRITER_SCORE"],

            df["BUYER_SCORE"]

        ).round(2)

        # ------------------------------------------------------
        # CONFIDENCE SCORE
        # ------------------------------------------------------

        df["CONFIDENCE_SCORE"] = (

            df["SIGNAL_STRENGTH"]

            .clip(upper=100)

        ).round(2)

        # ------------------------------------------------------
        # HIGH CONVICTION
        # ------------------------------------------------------

        df["HIGH_CONVICTION"] = np.where(

            df["CONFIDENCE_SCORE"] >= 70,

            "YES",

            "NO",

        )

        # ------------------------------------------------------
        # WRITER BIAS
        # ------------------------------------------------------

        bias = []

        for _, row in df.iterrows():

            signal = row["WRITER_SIGNAL"]

            if signal == "CALL_WRITING":

                bias.append("BEARISH")

            elif signal == "PUT_WRITING":

                bias.append("BULLISH")

            elif signal == "CALL_UNWINDING":

                bias.append("BULLISH")

            elif signal == "PUT_UNWINDING":

                bias.append("BEARISH")

            else:

                bias.append("NEUTRAL")

        df["WRITER_BIAS"] = bias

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

            # OI

            "OPEN_INT",
            "PREV_OI",
            "OI_CHANGE",
            "OI_CHANGE_PCT",

            # PREMIUM

            "PREMIUM",
            "PREV_PREMIUM",
            "PREMIUM_CHANGE",
            "PREMIUM_CHANGE_PCT",

            # POSITION

            "POSITION_TYPE",

            # SIGNALS

            "WRITER_SIGNAL",
            "BUYER_SIGNAL",

            "WRITER_SCORE",
            "BUYER_SCORE",

            "CALL_WRITER_SCORE",
            "PUT_WRITER_SCORE",

            "CALL_BUYER_SCORE",
            "PUT_BUYER_SCORE",

            "SIGNAL_STRENGTH",
            "CONFIDENCE_SCORE",
            "HIGH_CONVICTION",

            "WRITER_BIAS",
            "WRITER_ACTIVITY",

            # MARKET

            "SPOT_CLOSE",
            "FUTURE_CLOSE",
            "BASIS",

            # EXTRA

            "LIQUIDITY",
            "NOTIONAL",
            "TRADE_ACTIVITY",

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