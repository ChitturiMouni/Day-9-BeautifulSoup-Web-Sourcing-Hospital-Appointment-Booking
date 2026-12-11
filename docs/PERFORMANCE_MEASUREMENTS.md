# Performance Measurements

- Dependency import smoke check: **4.188 seconds**.
- Automated test suite: **6.421 seconds**.
- Test command exit code: **0**.

Live portal fetch time is measured per run and printed by the app. Network latency varies. Full dependency installation time is machine/network-specific; measure locally using `Measure-Command { pip install -r requirements.txt }`.
