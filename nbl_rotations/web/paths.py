"""Složky, se kterými web pracuje."""
from pathlib import Path
ROOT=Path(__file__).parent.parent.parent
SRC=ROOT/'build'        # mezivýsledky generátoru, jen přestavované sezóny
OUT=ROOT/'docs'         # výsledný web
DATA=OUT/'data/web'     # data stránek
STATIC=ROOT/'static'
