# Pipeline Sentinel

**A release check that remembers which test caught the last failure.**

A ticket shop is cutting its database pool from 10 connections to 3. One shopper can check out just fine. What happens when the ticket sale opens? Sentinel recalls a previous checkout failure, forecasts missed requests, runs the exact workload on the proposed build, then either stops the pipeline or stages the tested build.

[Watch the 54-second Hindsight demo](docs/Pipeline-Sentinel-Demo.mp4) · [View the verified Actions run](https://github.com/shivasangeeth12/Pipeline-Sentinel-repository/actions/runs/50067987818) · [Live setup](docs/LIVE.md)

**Verified with real Hindsight.** The [key-free integration run](https://github.com/shivasangeeth12/Pipeline-Sentinel-repository/actions/runs/50070138183) retrieved incident `DEP-251E1A1773` after a process restart. It predicted one missed checkout and blocked the three-connection candidate. The repaired build served all four. [See the recorded output](docs/EVIDENCE.md).

## Run it in one minute

Download and extract the repository. Install [Python 3.11 or newer](https://www.python.org/downloads/) if needed. On Windows double-click **Run-Demo.cmd**. Press Enter at each pause. In VS Code, open the project folder and use Terminal → New Terminal.

```powershell
py sentinel.py demo
py sentinel.py history
```

On Linux or macOS replace `py` with `python3`. No pip install is needed. The first run uses **offline SQLite rehearsal** with no cloud calls. Use **Run-Hindsight.cmd** with Docker Desktop for real Hindsight memory without API keys. **Run-Live.cmd** supports Hindsight Cloud. See the [live setup guide](docs/LIVE.md).

| Experiment | Pool | What the check measures | Outcome in a fresh demo |
| --- | ---: | --- | --- |
| A single smoke check | 3 | 1 of 1 served | PREVIEW only |
| A failed sale in the lab | 2 | 2 of 4 served | RECORDED |
| The same build as the preview | 3 | 3 of 4 served | BLOCK |
| Restore the pool | 10 | 4 of 4 served | ALLOW to local staging |

Sentinel compares the SHA-256 of the first and third builds. Only the test plan changes. Each stage runs in a fresh process. A judge can choose the workload with `py sentinel.py demo --shoppers 7 --interactive`. The gate replays the largest relevant failed burst it retrieves, so a previously larger experiment can increase the load.

## Live hackathon run

1. For the key-free route, use **Run-Hindsight.cmd** and continue at step 3. Alternatively, set up a dedicated Hindsight bank called `sentinel-tickets`. Run `py sentinel.py setup` once. Enter keys locally at the hidden prompts.
2. Run `py sentinel.py demo --live --interactive`. This requires a real Hindsight retain and recall. Add `--ai` for a Groq review that cites an incident and chooses a replay size. No automatic switch to SQLite occurs.
3. Connect [Band Desktop](https://www.band.ai/) to the read-only helper in [LIVE.md](docs/LIVE.md). Ask the agent to explain the comparison and identify the recalled incident.
4. Use [the judging script](docs/DEMO.md) and [team materials](docs/TEAM.md). Record a live run for submission. Offline rehearsal by itself does not satisfy the event's Hindsight requirement.

## Try the individual commands

```powershell
py sentinel.py preview examples/repeat.json
py sentinel.py lab examples/incident.json --shoppers 4 --offline
py sentinel.py gate examples/repeat.json --offline
py sentinel.py gate examples/smaller-safe.json --offline
py sentinel.py gate examples/invalid.json --offline
py sentinel.py history
py -m unittest discover -s tests -v
```

The third and fifth commands intentionally exit with code 2. A normal integration uses `py sentinel.py gate --live` against `shop/infra.json`. With no successful recall of a recent failed burst, it holds the candidate for review. Run the lab in an isolated environment to capture a reproducible incident.

| Decision | Exit | Effect |
| --- | ---: | --- |
| PREVIEW or RECORDED | 0 | Observation or lab experiment only. Never deploy from this exit code. |
| ALLOW | 0 | The gate alone writes a new local staging file. |
| BLOCK | 2 | Build or checkout failure. Previous staged file remains in place. |
| REVIEW | 3 | Missing evidence, unavailable service or an incomplete check. Investigate before continuing. |

`.sentinel/demo.json` contains the comparison. `.sentinel/latest.json` is the latest receipt. Inspect `.sentinel/runs/` for individual decisions. The offline and live builds use separate folders. Run `py .sentinel/offline/checkout.pyz 4` to send a wave to the approved offline artifact.

## Architecture

```mermaid
flowchart TD
  A[Git revision and pool config] --> B[Build checkout.pyz]
  B --> C[Recall Hindsight incidents]
  C --> D[Select failed load and predict misses]
  C --> E[Optional Groq review]
  E --> D
  D --> F[Run smoke check and replay]
  F --> G[Record measured outcomes]
  G --> C
  G --> H{Release gate}
  H -->|Pass| I[Local staging]
  H -->|Failure or uncertainty| J[Block or review]
  H --> K[JSON receipt for Band]
```

- **Collector and builder** read the Git revision and previous pool, validate the proposed config, and package only the bundled service and capacity.
- **Memory** stores the run ID, time, revision, capacity change, stage and observed counts. Hindsight retrieves facts from the dedicated bank. Sentinel validates their metadata, removes duplicate incident IDs and ignores evidence older than 30 days.
- **Agent** selects a past failing wave, estimates how many simultaneous checkouts exceed capacity and runs the check. Optional Groq output must cite a retrieved failure with its exact workload. A model cannot run commands, reduce the mandatory workload or grant release.
- **Gate** promotes the exact tested archive only after actual checks succeed and storage is confirmed. A passed check is distinct from a deployment. The local receipt records whether promotion occurred.
- **Band** reads a limited comparison or latest report. It has no deployment or shell tool in this bridge.

## Scope and verification

The ticket service uses worker threads, bounded connection leases and in-memory SQLite snapshot reads. Requests overlapping in a burst must acquire a connection immediately. The observed misses are synthetic lab outcomes. The forecast is a simple capacity estimate for this model, never a probability or a prediction of real revenue. This project handles one checkout service and one infrastructure setting. It does not deploy to production or run arbitrary repository code. Only run trusted copies of this project.

See [tests](tests/test_pipeline.py) for process restarts, malformed evidence, build errors, HTTP contract simulations, staging integrity and Band tool checks. The ordinary CI workflow uses no provider secrets. The manual Hindsight workflow is separate.

## Public simulator

Use the browser to choose 4–10 shoppers and run the same Python CLI in a temporary directory. Each run has its own SQLite rehearsal memory, is limited to 35 seconds and is discarded after returning a filtered JSON report. Only one run is accepted at a time. The Hindsight replay is a separate narrated recording of the verified integration. No provider keys, arbitrary commands, production deployments or access to private files are required by the public app.

For a local preview use the following commands.

```sh
python -m pip install -r requirements-demo.txt
python -m uvicorn showcase:app --host 127.0.0.1 --port 8080 --lifespan off --ws none
```

The Render web service uses a single worker on 0.0.0.0 with the PORT supplied by Render and a /healthz probe. Run the test suite in the build step before starting the service. Only publish from a trusted branch.
