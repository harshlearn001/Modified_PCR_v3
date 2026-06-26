#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module  : feature_engine.py
Version : 3.0.0

Purpose
-------
Creates quantitative feature matrix from
Option + Future + Spot data.

This is the foundation engine for:

    • OI Engine
    • Writer Engine
    • Strike Engine
    • Pressure Engine
    • PCR Engine
    • Smart Money Engine

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from engine.validator import DataValidator


class FeatureEngine:
    """
    Feature Engineering Engine

    Creates one feature row for every option contract.
    """

    # ==========================================================
    # INIT
    # ==========================================================

    def __init__(self):

        self.validator = DataValidator()

    # ==========================================================
    # SAFE DIVIDE
    # ==========================================================

    @staticmethod
    def safe_divide(a, b):

        if b is None:
            return 0.0

        if b == 0:
            return 0.0

        try:
            return float(a) / float(b)
        except Exception:
            return 0.0

    # ==========================================================
    # NORMALIZE OPTION TYPE
    # ==========================================================

    @staticmethod
    def normalize_option_type(df):

        df = df.copy()

        if "OPT_TYPE" not in df.columns:
            raise ValueError("OPT_TYPE column missing.")

        df["OPT_TYPE"] = (

            df["OPT_TYPE"]

            .astype(str)

            .str.upper()

            .replace({

                "CE": "CE",

                "CALL": "CE",

                "PE": "PE",

                "PUT": "PE"

            })

        )

        return df

    # ==========================================================
    # VALIDATE INPUTS
    # ==========================================================

    def validate_inputs(

        self,

        option_df,

        future_df,

        spot_df,

    ):

        self.validator.validate_option(option_df)

        self.validator.validate_future(future_df)

        self.validator.validate_spot(spot_df)

    # ==========================================================
    # BUILD
    # ==========================================================

    def build(

        self,

        option_df: pd.DataFrame,

        future_df: pd.DataFrame,

        spot_df: pd.DataFrame,

        atm: float,

        strike_interval: float,

    ) -> pd.DataFrame:

        # ------------------------------------------------------
        # VALIDATE
        # ------------------------------------------------------

        self.validate_inputs(

            option_df,

            future_df,

            spot_df,

        )

        # ------------------------------------------------------
        # COPY
        # ------------------------------------------------------

        df = option_df.copy()

        df = self.normalize_option_type(df)

        # ------------------------------------------------------
        # BASIC INFORMATION
        # ------------------------------------------------------

        df["ATM"] = atm

        df["STRIKE_INTERVAL"] = strike_interval

        if strike_interval <= 0:

            strike_interval = 1

        # ------------------------------------------------------
        # DISTANCE
        # ------------------------------------------------------

        df["DISTANCE"] = (

            df["STRIKE_PRICE"]

            - atm

        )

        df["ABS_DISTANCE"] = (

            df["DISTANCE"]

            .abs()

        )

        df["ATM_LEVEL"] = (

            df["DISTANCE"]

            / strike_interval

        ).round().astype(int)

        # ------------------------------------------------------
        # OPTION SIDE
        # ------------------------------------------------------

        df["SIDE"] = np.where(

            df["OPT_TYPE"] == "CE",

            "CALL",

            "PUT",

        )

        # ------------------------------------------------------
        # PREMIUM
        # ------------------------------------------------------

        df["PREMIUM"] = (

            df["CLOSE_PRICE"]

            .fillna(0)

            .astype(float)

        )

        # ------------------------------------------------------
        # PRICE CHANGE
        # ------------------------------------------------------

        df["PRICE_CHANGE"] = (

            df["CLOSE_PRICE"]

            -

            df["OPEN_PRICE"]

        )

        df["PRICE_CHANGE_PCT"] = np.where(

            df["OPEN_PRICE"] == 0,

            0,

            (

                df["PRICE_CHANGE"]

                /

                df["OPEN_PRICE"]

            )

            * 100,

        ).round(2)

        # ------------------------------------------------------
        # PRICE DIRECTION
        # ------------------------------------------------------

        df["PRICE_DIRECTION"] = np.where(

            df["PRICE_CHANGE"] > 0,

            "UP",

            np.where(

                df["PRICE_CHANGE"] < 0,

                "DOWN",

                "FLAT",

            )

        )

        # Remaining feature generation continues in Part 2...
        # ------------------------------------------------------
        # SPOT PRICE
        # ------------------------------------------------------

        if not spot_df.empty:

            if "CLOSE" in spot_df.columns:

                spot_close = float(

                    spot_df.iloc[0]["CLOSE"]

                )

            else:

                spot_close = float(

                    spot_df.iloc[0]["CLOSE_PRICE"]

                )

        else:

            spot_close = np.nan

        df["SPOT_CLOSE"] = spot_close

        # ------------------------------------------------------
        # FUTURE PRICE
        # ------------------------------------------------------

        if not future_df.empty:

            if "CLOSE_PRICE" in future_df.columns:

                future_close = float(

                    future_df.iloc[0]["CLOSE_PRICE"]

                )

            else:

                future_close = float(

                    future_df.iloc[0]["CLOSE"]

                )

        else:

            future_close = np.nan

        df["FUTURE_CLOSE"] = future_close

        # ------------------------------------------------------
        # BASIS
        # ------------------------------------------------------

        if pd.notna(future_close) and pd.notna(spot_close):

            basis = future_close - spot_close

        else:

            basis = np.nan

        df["BASIS"] = basis

        # ------------------------------------------------------
        # LIQUIDITY
        # ------------------------------------------------------

        trade_qty = (

            df["TRD_QTY"]

            if "TRD_QTY" in df.columns

            else 0

        )

        trade_count = (

            df["NO_OF_TRADE"]

            if "NO_OF_TRADE" in df.columns

            else 0

        )

        df["LIQUIDITY"] = (

            df["PREMIUM"]

            *

            trade_qty

            *

            (

                1 +

                trade_count.fillna(0) / 100000

                if hasattr(trade_count, "fillna")

                else 1

            )

        ).round(2)

        # ------------------------------------------------------
        # TRADE ACTIVITY
        # ------------------------------------------------------

        if "NO_OF_TRADE" in df.columns:

            df["TRADE_ACTIVITY"] = (

                df["NO_OF_TRADE"]

                .fillna(0)

            )

        else:

            df["TRADE_ACTIVITY"] = 0

        # ------------------------------------------------------
        # NOTIONAL VALUE
        # ------------------------------------------------------

        if "NOTION_VAL" in df.columns:

            df["NOTIONAL"] = (

                df["NOTION_VAL"]

                .fillna(0)

            )

        else:

            df["NOTIONAL"] = (

                df["OPEN_INT"]

                *

                df["PREMIUM"]

            ).round(2)

        # ------------------------------------------------------
        # MONEYNESS
        # ------------------------------------------------------

        df["MONEYNESS"] = "ATM"

        ce = df["OPT_TYPE"] == "CE"

        pe = df["OPT_TYPE"] == "PE"

        df.loc[

            ce & (df["STRIKE_PRICE"] < atm),

            "MONEYNESS"

        ] = "ITM"

        df.loc[

            ce & (df["STRIKE_PRICE"] > atm),

            "MONEYNESS"

        ] = "OTM"

        df.loc[

            pe & (df["STRIKE_PRICE"] > atm),

            "MONEYNESS"

        ] = "ITM"

        df.loc[

            pe & (df["STRIKE_PRICE"] < atm),

            "MONEYNESS"

        ] = "OTM"

        # ------------------------------------------------------
        # ZONE
        # ------------------------------------------------------

        df["ZONE"] = "OUTSIDE"

        for i in range(-5, 6):

            if i == 0:

                label = "ATM"

            elif i > 0:

                label = f"ATM+{i}"

            else:

                label = f"ATM{i}"

            df.loc[

                df["ATM_LEVEL"] == i,

                "ZONE"

            ] = label

        # ------------------------------------------------------
        # INTRINSIC VALUE
        # ------------------------------------------------------

        call_intrinsic = (

            spot_close

            -

            df["STRIKE_PRICE"]

        ).clip(lower=0)

        put_intrinsic = (

            df["STRIKE_PRICE"]

            -

            spot_close

        ).clip(lower=0)

        df["INTRINSIC"] = 0.0

        df.loc[

            ce,

            "INTRINSIC"

        ] = call_intrinsic

        df.loc[

            pe,

            "INTRINSIC"

        ] = put_intrinsic

        # ------------------------------------------------------
        # TIME VALUE
        # ------------------------------------------------------

        df["TIME_VALUE"] = (

            df["PREMIUM"]

            -

            df["INTRINSIC"]

        ).clip(lower=0)

        # ------------------------------------------------------
        # TIME VALUE RATIO
        # ------------------------------------------------------

        df["TIME_VALUE_RATIO"] = np.where(

            df["PREMIUM"] > 0,

            (

                df["TIME_VALUE"]

                /

                df["PREMIUM"]

            ),

            0,

        ).round(4)

        # ------------------------------------------------------
        # Continue with sorting and final column layout in Part 3...
        # ------------------------------------------------------
        # STRIKE ORDER
        # ------------------------------------------------------

        df["STRIKE_ORDER"] = (

            df["STRIKE_PRICE"]

            .rank(

                method="dense"

            )

            .astype(int)

        )

        # ------------------------------------------------------
        # KEEP ATM ±5 STRIKES
        # ------------------------------------------------------

        max_distance = strike_interval * 5

        df = df[

            df["ABS_DISTANCE"] <= max_distance

        ].copy()

        # ------------------------------------------------------
        # SORT
        # ------------------------------------------------------

        df = df.sort_values(

            [

                "STRIKE_PRICE",

                "OPT_TYPE",

            ],

            ascending=[

                True,

                True,

            ]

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

            # ATM

            "ATM",

            "STRIKE_INTERVAL",

            "ATM_LEVEL",

            "ZONE",

            # DISTANCE

            "DISTANCE",

            "ABS_DISTANCE",

            "MONEYNESS",

            # OPTION VALUE

            "PREMIUM",

            "INTRINSIC",

            "TIME_VALUE",

            "TIME_VALUE_RATIO",

            # OI

            "OPEN_INT",

            # PRICE

            "OPEN_PRICE",

            "HI_PRICE",

            "LO_PRICE",

            "CLOSE_PRICE",

            "PRICE_CHANGE",

            "PRICE_CHANGE_PCT",

            "PRICE_DIRECTION",

            # VOLUME

            "TRD_QTY",

            "NO_OF_CONT",

            "NO_OF_TRADE",

            # DERIVED

            "LIQUIDITY",

            "TRADE_ACTIVITY",

            "NOTIONAL",

            # MARKET

            "SPOT_CLOSE",

            "FUTURE_CLOSE",

            "BASIS",

            # EXTRA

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
        # FINAL CLEANUP
        # ------------------------------------------------------

        df = df.replace(

            [

                np.inf,

                -np.inf,

            ],

            0,

        )

        df = df.fillna(0)

        # ------------------------------------------------------
        # RETURN
        # ------------------------------------------------------

        return df