#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
============================================================
Modified_PCR_v3

MASTER RUNNER

Runs Complete Institutional Pipeline

Author : Harshal + ChatGPT
============================================================
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from tests.test_pipeline import main


def banner():

    print("=" * 70)
    print("           MODIFIED PCR V3")
    print("        MASTER PIPELINE RUNNER")
    print("=" * 70)
    print()


def footer():

    print()
    print("=" * 70)
    print("PIPELINE FINISHED SUCCESSFULLY")
    print("=" * 70)


def run():

    banner()

    main()

    footer()


if __name__ == "__main__":
    run()