# Telemetry Integrity

A dependency-free command-line tool that checks ISO-8601 telemetry timestamps for invalid or missing values, duplicates, backward clock steps, and intervals above a chosen limit. It reports row numbers and JSON output for reproducible data-quality checks.

## Run

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
python -m telemetry_integrity examples/sample.csv --max-gap-seconds 3
```

The CLI exits 0 when clean, 1 when it finds a data-quality issue, and 2 for input/usage errors. It treats naive timestamps as UTC and compares instants after timezone normalization.

## Scope

This checks timestamp integrity only. It does not infer sensor calibration, detect scientifically invalid values, repair data, or establish that a dataset is authentic. The tool does not modify input files. MIT licensed. AI assistance was used to draft this prototype; the student should inspect, reproduce, and understand it before claiming authorship.
