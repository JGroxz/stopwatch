# ⏱ Stopwatch

A context manager for measuring execution time of code blocks in Python.

## Installation

Add to your project with `uv`:

```bash
uv add stopwatch
```

## Usage

Use as a context manager to time your code blocks:

```python
import time
from stopwatch import Stopwatch

with Stopwatch() as sw:
    time.sleep(1.5)  # <- pretend we are doing something time-consuming here

print(f"{sw.elapsed:.1f} seconds")  # 1.5 seconds
print(f"{sw.elapsed_ms:1f} milliseconds")  # 1500.0 milliseconds
print(f"{sw.elapsed_pretty}")  # 1.5 s
print(sw)  # ⏱ 1.5 s (stopped)
```
