# 🔬 MagPerf Findings

> [!success] LHR = proximity channel
> Baseline noise is only ~9 counts, so even a hand at **2cm** shows up clearly (~6σ).

> [!failure] Rp = touch-only
> Baseline std is ~380 and drifts, so Rp only picks up direct contact.

**So:** build detection logic on **LHR**. Use Rp as a contact/confirmation signal.

Source data: [[2026-10-24 Hand Proximity Run]]
