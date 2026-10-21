#!/usr/bin/env python3
"""Run the same self-contained demo shipped in installed skills."""
from pathlib import Path
import runpy

if __name__ == "__main__":
    runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills" /
                       "project-memory" / "scripts" / "demo.py"), run_name="__main__")
