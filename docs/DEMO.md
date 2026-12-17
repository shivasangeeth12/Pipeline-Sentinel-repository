# A three-minute live demo

**Opening line**

“Four people want a concert ticket at the same second. One basic test just passed. Would you let this release go live?”

## Before judges arrive

- Rehearse with `py sentinel.py demo --offline`. Check the terminal at 100 columns or wider. Use large type and hide all secret settings.
- Verify your dedicated Hindsight bank and Band agent using [the setup guide](LIVE.md). Leave the Hindsight evidence view open. Use a fresh dedicated bank for a clean four-shopper demo.
- Start `py sentinel.py demo --live --interactive`. Include `--ai` only if you have verified the extra Groq review. If you want the judges to choose a load, add `--shoppers 7` and substitute their selection from 4 through 10.
- Record the live attempt locally. Keep the offline walkthrough as a clearly labelled backup. Do not present a rehearsal as online evidence.

| Time | Do this | Say this |
| --- | --- | --- |
| 0–20 s | Run the preview. Point at 1/1 and the pool of three. | “This change saves connections. One customer can still check out. What workload did we miss?” |
| 20–45 s | Run the lab. Show two missed checkouts with a pool of two. | “This recreates an incident. Hindsight keeps the change, the actual load and the effect on checkout.” |
| 45–75 s | Press Enter. Point at the new process, the old ID, the forecast and 3/4. | “Same candidate. A previous failure changed which test we ran. The evidence predicted one miss. The check confirmed it.” |
| 75–100 s | Point to BLOCK. Run the repair. | “The failed build never replaced staging. With ten connections, all four get through.” |
| 100–130 s | Open the incident in Hindsight. Ask Band to compare the receipts. | “This ID links the warning to a measured result. Our teammates can review it without deploy access.” |
| 130–160 s | Show the matching first and third hashes and the Actions logs. | “The build stayed the same. The extra test made the difference. Our gate also runs on code changes.” |
| 160–180 s | Close on the customer impact. | “We caught a repeat checkout failure before release. Next we would calibrate the replay against a real service's traffic and timeout limits.” |

## Questions to rehearse

**Why use memory if this can be a unit test?** A fixed regression test is valuable once a failure is known. The agent links a new change to an old failed workload, selects a test and shows the evidence that motivated it. A team should still add stable regressions to its permanent suite.

**Why is this safer than asking a model to approve changes?** The model can recommend only a previously observed workload. The policy keeps the largest recalled failure and measures the current build. The model cannot bypass the outcome.

**What exactly is real?** Git tracking, packaging, threads, SQLite reads, process restarts, return codes, tests and staging writes execute. The shoppers, demand and service are a lab model. Live Hindsight requires a configured service. The optional language model has no production credentials.

**What if memory is unavailable?** The gate returns REVIEW. Show the blocked promotion, then switch to the labelled rehearsal only if needed.

**What metric matters?** Show missed checkouts in the controlled wave, repeat incident IDs retrieved, false blocks on smaller safe changes and elapsed milliseconds per step. Avoid extrapolating to money saved.
