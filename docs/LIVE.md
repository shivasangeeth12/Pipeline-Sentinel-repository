# Run the Hindsight and Band demonstration

**Keep credentials private.** Do not send keys in a chat, put them in a command that saves history, commit them, or show them in a recording. Use only synthetic checkout data for this project.

## 1. Pick a memory store

**Local Hindsight without API keys.** If Docker Desktop is already running on Windows, double-click **Run-Hindsight.cmd**. The first download includes the server and embedding models, so set it up before presenting. This option needs no cloud key and makes no generative model calls. It uses Hindsight's chunk storage and semantic recall. You can inspect the ticket bank in the [local control panel](http://127.0.0.1:9999/). The named volume keeps memory between restarts.

The same steps in PowerShell are below. Wait for the health URL to return success before the demo. Press Enter for each stage. Stop the server once you have viewed the evidence.

```powershell
docker compose -f compose.local.yaml up -d
curl.exe --fail http://127.0.0.1:8888/health/ready
$env:HINDSIGHT_URL = "http://127.0.0.1:8888"
$env:BANK_ID = "sentinel-tickets"
py sentinel.py demo --live --interactive
docker compose -f compose.local.yaml down
```

In GitHub Actions select **Hindsight integration** to repeat this on a clean runner. This does not require local Docker. GitHub runner allowances apply. The test checks that the run finishes while the offline SQLite memory file is absent. Download the semantic-replay artifact for comparison. The GitHub test server is temporary.

**Cloud is an alternative if Docker is unavailable.** Sign in to [Hindsight Cloud](https://ui.hindsight.ai/), create an isolated memory bank with ID `sentinel-tickets` and make an API key that can retain and recall in that bank. Use an empty bank for the first comparison. The event PDF lists promo code `MEMHACK1218` for the billing section after registration. Check current eligibility and usage before enabling any paid service. The offline practice run costs nothing and works without an account.

From the extracted folder in VS Code run the following.

```powershell
py sentinel.py setup
py sentinel.py demo --live --interactive
```

Setup prompts for the Hindsight key, the bank ID and optionally a [Groq key](https://console.groq.com/keys). The hidden prompts show no characters as you type. They store **plaintext** settings in the ignored file `.sentinel/keys.json`. Use a trusted personal computer. The settings stay out of the source archive. On a shared machine use process environment variables from a secret manager instead. Run setup again to replace local settings. Remove the local file after the event if appropriate. Revoke any exposed key.

**With Groq** run `py sentinel.py demo --live --ai --interactive`. The default model is `openai/gpt-oss-20b`. Hindsight does the memory retrieval. Groq proposes an incident and test size and explains risk. Without this option the policy selects the largest retrieved failure directly. A requested AI review that cannot be validated holds a passing candidate. A measured failure always blocks.

**Optional self-hosted route with model-based extraction.** With Docker and a Groq key provided through the environment, run `docker compose up -d`. Wait for the service and open [the local Hindsight UI](http://127.0.0.1:9999/) to prepare a dedicated bank. This mode still sends data to the configured model provider. Do not use cloud keys with a local server. In a new terminal without a cloud settings file run the following.

```powershell
$env:HINDSIGHT_URL = "http://127.0.0.1:8888"
$env:BANK_ID = "sentinel-tickets"
py sentinel.py demo --live
```

Stop with `docker compose down`. Its named volume keeps data. The compose file follows upstream's latest image for setup convenience. Pin an image digest before a team deployment.

| Setting | Purpose |
| --- | --- |
| HINDSIGHT_API_KEY | Required for cloud mode. |
| HINDSIGHT_URL | Defaults to https://api.hindsight.ai. The older https://api.hindsight.vectorize.io and local loopback HTTP ports are accepted. Use the API host shown by your instance. |
| BANK_ID | Defaults to sentinel-tickets. Use different banks for unrelated projects or larger workloads. |
| GROQ_API_KEY and GROQ_MODEL | Needed key and optional model override for the additional AI review. Choose a model supporting strict JSON Schema. |
| SENTINEL_HOME | Optional directory for all local state. Keep it private and outside tracked source. Use the same value for Band. |

## 2. Verify the learning loop

When the agent prints RECORDED, copy the incident ID. Find the same ID in Hindsight and in the next process's Recalled line. Show the planned burst before its measured result. Verify the final decision in `.sentinel/demo.json` with `complete` equal to true. The first and third SHA-256 values must match. Only the last step may set `promoted` to true.

The live path sends only the typed incident fields and a templated description. It avoids raw Git diffs, customer data, terminal logs and environment variables. Hindsight uses a synchronous [retain](https://docs.hindsight.ai/api-reference/retain-memories/) with the ID as document ID and a structured record in metadata. [Recall](https://hindsight.ai/oss/developer/api/recall) returns facts. Fact text is never treated as an instruction. Sentinel selects tagged records with the expected schema, checks IDs and timestamps, then reconstructs which workload to run. The evidence assumes a trusted bank with controlled write access.

The lab holds database connections until all shoppers try to borrow one. For a burst of N and a pool P, immediate misses are estimated as max(0, N − P). Memory supplies N. Threaded execution measures the result independently. A real service might queue requests instead. History changes the test selection here, without retraining a model.

## 3. Give Band a read-only view

Install and use [Band Desktop](https://www.band.ai/). Create or select a project agent. In its [MCP settings](https://docs.band.ai/band-desktop/agents), choose Add server. If your client supports a local stdio server, use the command and argument printed below on Windows. Paste the executable and script as separate fields.

```powershell
py -c "import sys; print(sys.executable)"
(Resolve-Path .\band_bridge.py).Path
```

Name the server `pipeline-sentinel`. Use the first line as the command and the second as its sole argument. Restart the agent session as needed. The two local tools are `sentinel_demo` and `sentinel_last_gate`. They read fixed receipts, have no arguments, and do not deploy, edit files or forward credentials. They do return synthetic IDs, counts, artifact hashes and commit references to the client.

> Use sentinel_demo. Explain the difference between the first and third tests to a new developer. Quote the actual recalled ID and served count. Check whether their build hashes match and whether the final build was staged. Identify which memory backend was used. If the run is incomplete, say so.

If the desktop client does not expose local stdio, run `py sentinel.py history`, copy **only the synthetic decision output** into Band and ask it to prepare a release handoff. Capture the actual reply and accurately describe the manual path. Never attach keys.json. Every participant should use the desktop app per the event brief.

## 4. Run on GitHub

The automatic Checkout release workflow uses offline memory and no paid services. It builds from shop/infra.json, uses the previous revision as the baseline when available and uploads a staged archive only after a pass. Each runner starts with fresh offline history.

For cloud testing, configure the **sentinel-demo** environment in your repository settings. Supply HINDSIGHT_API_KEY as a secret and optionally GROQ_API_KEY. Use BANK_ID and HINDSIGHT_URL as variables only if the defaults differ. Limit access to the reviewed main branch. In Actions choose **Hindsight live demo**, select main, and run it. The manual workflow stores synthetic records in your bank and can consume API quota. It never publishes to production.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| py is unavailable | Install Python 3.11 or later, reopen the terminal and try python instead of py. |
| REVIEW with HTTP 401, 403 or 404 | Check the API host, key permissions and bank ID. Cloud and local endpoints are different. |
| REVIEW after retain | Verify the incident in the Hindsight UI. After indexing, run the gate with the exact ID using `py sentinel.py gate examples/repeat.json --live --require DEP-XXXXXXXXXX`. Replace the entire sample ID. |
| No usable metadata | Use a dedicated bank. Inspect the retained document's metadata and the version of the Hindsight API. |
| Groq review fails | Check key, quota and [structured output support](https://console.groq.com/docs/structured-outputs). A separate run without --ai still uses Hindsight if --live is set. |
| More than four shoppers appear | A larger failure was recalled. Use a separate empty bank to repeat the four-shopper exercise. |
| A new demo has no finished comparison | Check history and run one demo at a time. The latest receipt belongs to the last process that finished. |
