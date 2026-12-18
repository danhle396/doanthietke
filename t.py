#!/usr/bin/env python3
"""Run one riscv-test on the pipeline core without writing to results/.

Usage: .venv/bin/python t.py add
"""
import sys

sys.path.insert(0, "scripts")
import run_isa  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("Cach dung: .venv/bin/python t.py add")

rows = run_isa.run_config("m1c1_bp2", {sys.argv[1]})[1]
if not rows:
    sys.exit("Khong co test ten: " + sys.argv[1])
for r in rows:
    print(r["test"], r["result"], r["note"])
