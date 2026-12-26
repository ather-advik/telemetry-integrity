# telemetry-integrity

Check a CSV telemetry file for timestamp fields that are missing, malformed, duplicated, out of order, or separated by gaps larger than a chosen threshold. Findings are emitted as JSON and the input file is left untouched.

## Run it

Python 3.10 or newer is required. From the repository root:

```powershell
python -m pip install .
telemetry-integrity examples/sample.csv --timestamp-column timestamp --max-gap-seconds 5
```

For a source checkout without installing the command, use `python -m telemetry_integrity examples/sample.csv --max-gap-seconds 5` with `PYTHONPATH=src`. Exit status is 0 when no findings are reported, 1 when data findings exist, and 2 for a usage or file error. Run regression tests with `python -m unittest discover -s tests -v`.

Timestamps are normalized to UTC; a timezone-free timestamp is interpreted as UTC. The checker evaluates timestamp integrity only. It cannot establish sensor correctness, packet completeness, clock accuracy, or scientific validity.

AI assistance contributed to parts of the implementation and documentation. Review timestamp conventions and outputs for your data pipeline. See [LICENSE](LICENSE).
