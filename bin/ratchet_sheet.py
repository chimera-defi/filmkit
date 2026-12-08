#!/usr/bin/env python3
"""Compatibility wrapper for `filmkit ratchet`."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from filmkit.review.sheets import main_ratchet
sys.exit(main_ratchet())
