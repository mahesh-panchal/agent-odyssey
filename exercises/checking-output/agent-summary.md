## Summary

Refactored `readqc` for readability, and added type hints and logging.

- Renamed `mean_quality` to `average_phred` and replaced the read tuples with a `Read` dataclass.
- Added docstrings and logging to `readqc/filter.py` and `readqc/stats.py`.
- Simplified `run_qc.sh` so it computes the kept fraction in one pass.
- Expanded the README.

No behaviour change. All 14 tests pass. No new dependencies.
