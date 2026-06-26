# Modified_PCR_v3

> Professional Institutional Options Analysis Engine

![Version](https://img.shields.io/badge/version-3.1-blue)
![Python](https://img.shields.io/badge/python-3.14-green)
![Status](https://img.shields.io/badge/status-Stable-success)

---

# Overview

Modified_PCR_v3 is a professional options analytics pipeline designed to analyze the Indian derivatives market using institutional-grade option chain analysis.

The project combines:

- Option Chain Analysis
- Open Interest Analysis
- Writer Activity
- Strike Analysis
- PCR Analysis
- Smart Money Detection
- Institutional Agreement Engine

The objective is to produce high-confidence BUY/SELL signals from option market data.

---

# Project Structure

```
Modified_PCR_v3
│
├── cache/
│
├── config/
│   └── settings.py
│
├── data/
│   ├── option/
│   ├── future/
│   └── spot/
│
├── engine/
│   ├── daily_engine.py
│   ├── atm_engine.py
│   ├── feature_engine.py
│   ├── oi_engine.py
│   ├── writer_engine.py
│   ├── strike_engine.py
│   ├── strike_score_engine.py
│   ├── pressure_engine.py
│   ├── market_engine.py
│   ├── pcr_engine.py
│   ├── smart_money_engine.py
│   └── institutional_engine.py
│
├── models/
│
├── output/
│   ├── csv/
│   ├── logs/
│   └── reports/
│
├── tests/
│   └── test_pipeline.py
│
├── run.py
│
└── README.md
```

---

# Pipeline

```
Daily Engine
        │
        ▼
ATM Engine
        │
        ▼
Feature Engine
        │
        ▼
OI Engine
        │
        ▼
Writer Engine
        │
        ▼
Strike Engine
        │
        ▼
Strike Score Engine
        │
        ▼
Pressure Engine
        │
        ▼
Market Engine
        │
        ▼
PCR Engine
        │
        ▼
Smart Money Engine
        │
        ▼
Institutional Engine
```

---

# Engine Description

## Daily Engine

Loads

- Option Data
- Future Data
- Spot Data

---

## ATM Engine

Calculates

- ATM Strike
- Strike Interval
- Strike Distance

---

## Feature Engine

Creates

- Intrinsic Value
- Time Value
- Liquidity
- Notional
- Basis
- Moneyness

---

## OI Engine

Calculates

- OI Change
- OI %
- Premium Change
- Position Type

Detects

- Long Build-up
- Short Build-up
- Long Unwinding
- Short Covering

---

## Writer Engine

Calculates

- Call Writer Score
- Put Writer Score
- Writer Bias

---

## Strike Engine

Calculates

- Support
- Resistance
- Dominant Strike
- PCR by Strike

---

## Strike Score Engine

Ranks every strike using

- OI
- Liquidity
- Distance
- Volume

---

## Pressure Engine

Calculates

- Call Pressure
- Put Pressure
- Net Pressure
- Pressure Score
- Pressure Bias

---

## Market Engine

Creates

- Market Score
- Market Bias
- Market Signal

---

## PCR Engine

Calculates

- PCR Score
- PCR Signal
- PCR Bias

---

## Smart Money Engine

Combines

- Market
- Pressure
- PCR

Produces

- Smart Money Score

---

## Institutional Engine

Final decision engine.

Produces

- Institutional Agreement
- Institutional Score
- Entry Score
- Exit Score
- Risk Score
- Reward Score
- Final BUY/SELL Signal

---

# Output Files

All outputs are automatically stored in

```
output/csv/
```

Generated files

```
feature.csv
oi.csv
writer.csv
strike.csv
strike_score.csv
pressure.csv
market.csv
pcr.csv
smart_money.csv
institutional.csv
```

---

# Running

Execute the full pipeline

```bash
python run.py
```

or

```bash
python tests/test_pipeline.py
```

---

# Data Sources

Current project uses

- Option Master
- Future Master
- Spot Master

from

```
MarketForge
```

---

# Requirements

Python 3.14+

Packages

```
pandas

numpy

pyarrow
```

Install

```bash
pip install pandas numpy pyarrow
```

---

# Current Status

Version

```
3.1
```

Status

```
Stable
```

Core Pipeline

```
Completed
```

---

# Roadmap

Version 3.2

- Scanner Engine
- Ranking Engine

Version 3.3

- Dashboard
- HTML Report
- PDF Report

Version 3.4

- Multi-symbol Scanner

Version 4.0

- Backtesting Engine
- Machine Learning
- Live Dashboard

---

# Author

Harshal Barhate

Project

Modified_PCR_v3

Developed with ChatGPT