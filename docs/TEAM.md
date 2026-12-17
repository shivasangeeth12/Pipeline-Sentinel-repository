# Team and submission kit

Use these five roles as a starting point. Combine integration and demo for four people. Each member should adapt their own material to the actual work they performed and check the organizers' separate content guide before posting. The problem statement refers to that guide without listing its detailed challenges.

| Owner | Verify before presenting | Evidence |
| --- | --- | --- |
| Integration lead | Run the four-step comparison in a clean folder. | Two matching candidate hashes and one final promotion. |
| Memory engineer | Retain and recall the exact lab ID through Hindsight. | Hindsight record alongside the Recalled line after process restart. |
| AI engineer | Exercise Groq's optional JSON review and invalid citation test. | A valid incident and a rejected unsupported recommendation. |
| DevOps engineer | Inspect the Actions run. Run an invalid config and a smaller safe change. | A failed build receipt and a successful release artifact. |
| QA and presenter | Verify the Band answer against demo.json and record the three-minute demo. | A Band handoff and a video without secrets. |

## Individual content drafts

### Integration lead

**Article — How to prove the test changed**

A demo can accidentally compare different versions of an app. Our ticket checkout experiment builds a small Python archive twice and compares its SHA-256 fingerprint. In the first run a single checkout succeeds. A later process replays a known burst on the exact same candidate. One request misses out. Checking the fingerprints makes the core result easy to explain. Keeping the build constant lets us show the effect of changing the test.

**Post**

Would you approve a release after one successful checkout? Our three-connection build passed once, then missed one of four concurrent requests. We compared both build fingerprints before drawing a conclusion.

**Short video**

Show 1/1, pause, and reveal 3/4. Zoom in on the equal hashes. End with “Same build. What changed was the test.”

### Memory engineer

**Article — A failure worth remembering**

A useful release memory needs more than the word “failed”. Capture which setting changed, how much traffic arrived, and what customers experienced. Pipeline Sentinel keeps those facts with a deployment ID. In live mode, Hindsight retrieves earlier checkout incidents. The gate validates the metadata, ignores duplicates and checks freshness before replay. The strongest proof is to start another process and find the original ID in its test plan.

**Post**

What should a release agent remember? For our checkout experiment, the important detail was how many requests arrived together. The next build can replay that workload.

**Short video**

Record the Hindsight document and next-process recall. Highlight the matching ID and explain why the workload matters. Use the actual live evidence.

### AI engineer

**Article — An AI reviewer with a limited job**

A confident answer cannot tell us whether a checkout works. We give the reviewer a smaller job. It reads typed results and suggests a past test. Code checks the returned ID and workload against the retrieved records. A made-up citation sends the candidate to review. Even a low-risk recommendation cannot reverse a failed checkout test. This separation keeps the recommendation inspectable.

**Post**

Our release agent can propose a replay. It cannot run arbitrary commands or approve a failed build. The most useful test gives it an optimistic response and checks that the gate still blocks.

**Short video**

Show a real model review if available. Run the test test_low_model_risk_cannot_override_failure and label its model response as simulated.

### DevOps engineer

**Article — How a failed build stays out of staging**

A pipeline should make a wrong decision visible. Our gate returns a nonzero exit code for a failure or an unresolved review. Only a passing candidate reaches the archive upload step. One regression test stages a working build, tries a failing one and compares the staged bytes afterwards. This checks the outcome a developer cares about. The last approved build should still be there.

**Post**

A red warning alone cannot stop a release. We verified that a failed checkout leaves the previous staging file untouched.

**Short video**

Show the approved archive, run the blocking example and rerun the staged checkout. Finish on the GitHub Actions evidence.

### QA and presenter

**Article — Give the audience control of the load**

A fixed demo can hide a fixed answer. Let a judge choose how many people arrive at once. Our rehearsal accepts four to ten shoppers. With seven simultaneous shoppers and three slots the lab estimates four misses. We can then compare that estimate with the executed checkout wave. The final step asks a teammate to explain the evidence from the read-only Band tools.

**Post**

Pick a number from four to ten. That is how many people will try our checkout together. Can a build that passed one shopper handle your crowd?

**Short video**

Ask for a number, enter the chosen workload, and show the result. Capture Band's actual reply only after checking that no keys appear.

## Submission checklist

- [ ] Verify real Hindsight retention and recall across processes. Capture the incident ID.
- [ ] Each participant downloads and uses Band Desktop.
- [ ] Record the live comparison, affected checkout counts and safe recovery. Include an explanation of Hindsight.
- [ ] Confirm judges can access the repository through an organizer-approved method. Keep its visibility under the owner's control.
- [ ] Each member completes an original article, social post and video that match the official content guide.
- [ ] Check the demo recording for credentials and private details. Rehearse the live presentation and retain an offline backup.
