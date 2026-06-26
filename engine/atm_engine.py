#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : atm_engine.py
Version : 3.0.0

Purpose
-------
Detects

• Strike Interval
• ATM Strike
• ATM Level
• Distance
• ITM / ATM / OTM Zone

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import numpy as np
import pandas as pd


class ATMEngine:
    """
    ATM Detection Engine
    """

    def __init__(self):
        pass

    # =====================================================
    # Detect Strike Interval
    # =====================================================

    @staticmethod
    def strike_interval(
        strikes: pd.Series,
    ) -> int:

        strikes = (

            strikes
            .drop_duplicates()
            .sort_values()
            .to_numpy()

        )

        if len(strikes) < 2:
            return 1

        diff = np.diff(strikes)

        diff = diff[diff > 0]

        if len(diff) == 0:
            return 1

        return int(diff.min())

    # =====================================================
    # Detect ATM Strike
    # =====================================================

    @staticmethod
    def atm_strike(

        future_close: float,

        strikes: pd.Series,

    ) -> int:

        strikes = (

            strikes
            .drop_duplicates()
            .sort_values()

        )

        idx = (

            strikes
            .sub(future_close)
            .abs()
            .idxmin()

        )

        return int(strikes.loc[idx])

    # =====================================================
    # Build ATM Table
    # =====================================================

    def build(

        self,

        option_df: pd.DataFrame,

        future_close: float,

    ) -> pd.DataFrame:

        df = option_df.copy()

        interval = self.strike_interval(

            df["STRIKE_PRICE"]

        )

        atm = self.atm_strike(

            future_close,

            df["STRIKE_PRICE"]

        )

        # ---------------------------------------------

        df["ATM"] = atm

        df["STRIKE_INTERVAL"] = interval

        # ---------------------------------------------

        df["DISTANCE"] = (

            df["STRIKE_PRICE"]

            - atm

        )

        df["ABS_DISTANCE"] = (

            df["DISTANCE"]

            .abs()

        )

        # ---------------------------------------------

        df["ATM_LEVEL"] = (

            df["DISTANCE"]

            / interval

        ).astype(int)

        # ---------------------------------------------
        # Zone
        # ---------------------------------------------

        zone = []

        for level in df["ATM_LEVEL"]:

            if level == 0:

                zone.append("ATM")

            elif level > 0:

                zone.append("OTM")

            else:

                zone.append("ITM")

        df["ZONE"] = zone

        # ---------------------------------------------
        # Moneyness
        # ---------------------------------------------

        moneyness = []

        for _, row in df.iterrows():

            if row["OPT_TYPE"] in ("CE", "CALL"):

                if row["STRIKE_PRICE"] < atm:

                    moneyness.append("ITM")

                elif row["STRIKE_PRICE"] == atm:

                    moneyness.append("ATM")

                else:

                    moneyness.append("OTM")

            else:

                if row["STRIKE_PRICE"] > atm:

                    moneyness.append("ITM")

                elif row["STRIKE_PRICE"] == atm:

                    moneyness.append("ATM")

                else:

                    moneyness.append("OTM")

        df["MONEYNESS"] = moneyness

        # ---------------------------------------------
        # Sort
        # ---------------------------------------------

        df = df.sort_values(

            [

                "STRIKE_PRICE",

                "OPT_TYPE"

            ]

        )

        df.reset_index(

            drop=True,

            inplace=True

        )

        return df

    # =====================================================
    # Summary
    # =====================================================

    @staticmethod
    def summary(

        df: pd.DataFrame,

    ):

        print()

        print("=" * 70)

        print("ATM ENGINE")

        print("=" * 70)

        print(

            "ATM Strike      :",

            df.iloc[0]["ATM"]

        )

        print(

            "Strike Interval :",

            df.iloc[0]["STRIKE_INTERVAL"]

        )

        print()

        print(

            df[

                [

                    "STRIKE_PRICE",

                    "OPT_TYPE",

                    "ATM_LEVEL",

                    "ZONE",

                    "MONEYNESS",

                ]

            ]

        )

        print()

        print("=" * 70)