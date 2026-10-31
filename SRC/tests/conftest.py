import os
import sys

# The app's own package root (main.py adds the same folder). Nothing outside this repo.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
