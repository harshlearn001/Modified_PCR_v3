#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
=========================================================
Project : Modified_PCR_v3

Module : dataclasses.py

Purpose
-------
Shared data models used by all engines.

Author : Harshal + ChatGPT
=========================================================
"""

from dataclasses import dataclass
import pandas as pd


# ==========================================================
# ATM RESULT
# ==========================================================

@dataclass(slots=True)
class ATMResult:

    symbol: str

    trade_date: int

    future_close: float

    strike_interval: int

    atm_strike: int

    strike_table: pd.DataFrame


# ==========================================================
# MARKET RESULT
# ==========================================================

@dataclass(slots=True)
class MarketResult:

    summary: pd.DataFrame


# ==========================================================
# PCR RESULT
# ==========================================================

@dataclass(slots=True)
class PCRResult:

    summary: pd.DataFrame


# ==========================================================
# SMART MONEY RESULT
# ==========================================================

@dataclass(slots=True)
class SmartMoneyResult:

    summary: pd.DataFrame