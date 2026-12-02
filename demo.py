"""Run: python demo.py
Sends 12 EngineStatus frames over a simulated bus with one lost frame and one corrupted frame,
then decodes them and prints what the diagnostics found."""
from cantest.bus import VirtualBus
from cantest.diagnostics import diagnose, find_counter_gaps
from cantest.engine_message import FLAG_ENGINE_RUNNING, FLAG_OVERHEAT, ChecksumError, EngineStatus, decode, encode

bus = VirtualBus(drop_indices={5}, corrupt_indices={8})
for i in range(12):
    coolant = 85 + i * 3                      # slowly warming up, passes 110 C at the end
    flags = FLAG_ENGINE_RUNNING | (FLAG_OVERHEAT if coolant > 110 else 0)
    bus.send(encode(EngineStatus(rpm=800 + i * 450, coolant_c=coolant, throttle_pct=10 + i * 4, flags=flags, counter=i)))

counters, rows = [], []
for frame in bus.drain():
    try:
        s = decode(frame)
    except ChecksumError as e:
        rows.append(("--", "--", "--", "CHECKSUM_ERROR (frame rejected)"))
        continue
    counters.append(s.counter)
    rows.append((s.counter, f"{s.rpm:.0f}", s.coolant_c, ", ".join(diagnose(s)) or "ok"))

print(f"{'counter':>8} {'rpm':>6} {'coolant':>8}  diagnosis")
for r in rows:
    print(f"{r[0]!s:>8} {r[1]:>6} {r[2]!s:>8}  {r[3]}")
gaps = find_counter_gaps(counters)
print("\nLost-frame gaps (previous, current, lost):", gaps or "none")
