#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Project : Modified_PCR_v3

Module : validator.py
Version : 3.0.0

Purpose
-------
Universal validation engine.

Every engine validates its inputs before processing.

Author : Harshal + ChatGPT
============================================================
"""

from __future__ import annotations

import pandas as pd


class DataValidator:
    """
    Universal Data Validator
    """

    # =====================================================
    # REQUIRED SCHEMAS
    # =====================================================

    OPTION_COLUMNS = {
        "TRADE_DATE",
        "EXP_DATE",
        "STRIKE_PRICE",
        "OPT_TYPE",
        "OPEN_PRICE",
        "HI_PRICE",
        "LO_PRICE",
        "CLOSE_PRICE",
        "OPEN_INT",
        "TRD_QTY",
        "NO_OF_TRADE",
    }

    FUTURE_COLUMNS = {
        "TRADE_DATE",
        "EXP_DATE",
        "OPEN_PRICE",
        "HI_PRICE",
        "LO_PRICE",
        "CLOSE_PRICE",
        "OPEN_INT",
    }

    SPOT_COLUMNS = {
        "OPEN",
        "HIGH",
        "LOW",
        "CLOSE",
    }

    # =====================================================
    # EMPTY CHECK
    # =====================================================

    @staticmethod
    def check_empty(
        df: pd.DataFrame,
        name: str,
    ):

        if df is None:
            raise ValueError(f"{name} dataframe is None.")

        if df.empty:
            raise ValueError(f"{name} dataframe is empty.")

    # =====================================================
    # COLUMN CHECK
    # =====================================================

    @staticmethod
    def check_columns(
        df: pd.DataFrame,
        required,
        name,
    ):

        columns = {c.upper() for c in df.columns}

        missing = sorted(required - columns)

        if missing:

            raise ValueError(
                "\n"
                + "=" * 70
                + f"\n{name} VALIDATION FAILED\n"
                + "=" * 70
                + "\nMissing Columns\n\n"
                + "\n".join(missing)
            )

    # =====================================================
    # DUPLICATE CHECK
    # =====================================================

    @staticmethod
    def check_duplicates(
        df: pd.DataFrame,
        subset,
        name,
    ):

        if df.duplicated(subset=subset).any():

            raise ValueError(
                f"{name} contains duplicate rows."
            )

    # =====================================================
    # NUMERIC CHECK
    # =====================================================

    @staticmethod
    def check_numeric(
        df: pd.DataFrame,
        columns,
        name,
    ):

        for col in columns:

            if col not in df.columns:
                continue

            if not pd.api.types.is_numeric_dtype(df[col]):

                raise ValueError(
                    f"{name}: {col} must be numeric."
                )

    # =====================================================
    # OPTION VALIDATION
    # =====================================================

    def validate_option(
        self,
        df: pd.DataFrame,
    ):

        self.check_empty(df, "OPTION")

        self.check_columns(
            df,
            self.OPTION_COLUMNS,
            "OPTION",
        )

        self.check_numeric(
            df,
            [
                "STRIKE_PRICE",
                "OPEN_PRICE",
                "HI_PRICE",
                "LO_PRICE",
                "CLOSE_PRICE",
                "OPEN_INT",
                "TRD_QTY",
            ],
            "OPTION",
        )

        return True

    # =====================================================
    # FUTURE VALIDATION
    # =====================================================

    def validate_future(
        self,
        df: pd.DataFrame,
    ):

        self.check_empty(df, "FUTURE")

        self.check_columns(
            df,
            self.FUTURE_COLUMNS,
            "FUTURE",
        )

        self.check_numeric(
            df,
            [
                "OPEN_PRICE",
                "HI_PRICE",
                "LO_PRICE",
                "CLOSE_PRICE",
                "OPEN_INT",
            ],
            "FUTURE",
        )

        return True

    # =====================================================
    # SPOT VALIDATION
    # =====================================================

    def validate_spot(
        self,
        df: pd.DataFrame,
    ):

        self.check_empty(df, "SPOT")

        columns = {c.upper() for c in df.columns}

        if (
            "TRADE_DATE" not in columns
            and
            "DATE" not in columns
        ):

            raise ValueError(
                "SPOT must contain TRADE_DATE or DATE."
            )

        self.check_columns(
            df,
            self.SPOT_COLUMNS,
            "SPOT",
        )

        self.check_numeric(
            df,
            [
                "OPEN",
                "HIGH",
                "LOW",
                "CLOSE",
            ],
            "SPOT",
        )

        return True

    # =====================================================
    # GENERIC VALIDATION
    # =====================================================

    def validate(
        self,
        df: pd.DataFrame,
        required,
        name="DATA",
    ):

        self.check_empty(df, name)

        self.check_columns(
            df,
            required,
            name,
        )

        return True