# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

`sorted_fdupes.py` is a single-file Python 3 wrapper around the external `fdupes` CLI. It runs `fdupes -r -S` over the given directories and re-sorts the duplicate-file groups by byte size (ascending), so the largest space-wasting duplicates appear last in the output.

## Running

```bash
./sorted_fdupes.py -- /path/one /path/two   # scan listed directories
./sorted_fdupes.py                          # no '--' → scans current dir (".")
```

Arguments are taken from everything **after** a literal `--` delimiter. Without `--` (or with nothing after it), it defaults to `["."]`.

Requires the `fdupes` binary on `PATH` (the script checks and exits 1 if missing).

## Formatting / type checking

Code is formatted with `black` and type-checked with `mypy` (note the tracked `.mypy_cache/`). Run before committing:

```bash
black sorted_fdupes.py
mypy sorted_fdupes.py
```

There is no test suite, build step, or dependency manifest.

## Implementation notes

- fdupes output is read as **bytes** and split on `b"\n\n"` group boundaries, then each group is decoded with `errors="replace"`. This is deliberate: it avoids `UnicodeDecodeError` crashes on filenames with non-UTF-8 bytes. Preserve this bytes-first approach when modifying parsing.
- The size sort key is parsed from the leading integer of each group (the `-S` flag makes fdupes prefix groups with `<N> bytes each:`).
- Exit code conventions: `fdupes` returning exit 1 means "no duplicates" and is treated as success (exit 0); only other non-zero codes are reported as errors.
