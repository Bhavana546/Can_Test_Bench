# CAN Test Bench (Python)

A small, hardware-free test bench that practises the skills in an embedded testing and diagnostics role:
designing test cases, automating them with scripts, injecting faults, and diagnosing what went wrong.

**Honest scope:** this is a teaching project. It simulates CAN-style frames in pure Python. The message layout
(`EngineStatus`, ID 0x100) is an invented example, not a real J1939/DBC definition, and there is no real
hardware, HIL/SIL toolchain, LIN, Ethernet or XCP here.

## What it contains
| File | Purpose |
|---|---|
| `cantest/frame.py` | `CANFrame`: validates 11-bit and 29-bit IDs and the 8-byte limit |
| `cantest/engine_message.py` | encode/decode of one message: scaling, valid ranges, rolling counter, XOR checksum |
| `cantest/bus.py` | simulated bus; drops or corrupts frames by position, so runs are deterministic |
| `cantest/diagnostics.py` | example fault checks, lost-frame detection (rolling counter), heartbeat timeout detection |
| `tests/` | automated pytest cases: boundaries, invalid input, corruption, lost frames, wrap-around |
| `demo.py` | end-to-end demo that prints a diagnosis table |
| `cantest/python_can_adapter.py` | optional bridge to the `python-can` virtual bus (untested extra) |

## Run it (Windows PowerShell; on Mac/Linux use `source .venv/bin/activate`)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -v
python demo.py
```
Expect all tests to pass, then a table from the demo showing one lost frame (counter gap) and one rejected
corrupted frame, plus overheating faults near the end.

## How to explain the test design (for interviews)
- **Boundary tests:** min and max of every signal (rpm 0 and 8000, coolant -40 and 215, throttle 0 and 100).
- **Negative tests:** every out-of-range input is rejected, not silently accepted.
- **Fault injection:** a dropped frame shows up as a rolling-counter gap; a corrupted frame is caught by the checksum.
- **Wrap-around:** counter 255 -> 0 must not raise a false alarm, but a real gap across the wrap must.
- **Deterministic:** no randomness, so a failing test always fails the same way.

## Ideas to extend it (only claim what you actually do)
1. Run the optional `python-can` virtual bus demo (`pip install python-can`, then `python -m cantest.python_can_adapter`).
2. Add a second message (for example BatteryStatus for a battery energy storage system) with its own tests.
3. Write a test report to a file (pytest `--junitxml=report.xml`).
4. Read about CAN, LIN and XCP and write a one-page summary in your own words.
