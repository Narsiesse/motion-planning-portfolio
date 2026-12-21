# Stage cards

1. Sense: fresh frame, heartbeat age, GPS age/sigma.
2. Estimate: believed pose only; true pose checker-only.
3. Plan: A* replan, safety buffer, stale-map correction.
4. Act: speed caps by traction/load/trailer; crawl low confidence.
5. Hold: blank sensor, lost heartbeat, sigma over bar.
6. Resume: hysteresis, two good steps / sigma recovery.
7. Grade: prediction, checker, miss/trade standing.
