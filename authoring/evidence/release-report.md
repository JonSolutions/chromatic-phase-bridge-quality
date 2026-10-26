# Chromatic phase bridge: quality-review repair and release audit

**Status: locally validated repair candidate, not hosted-release certified.** This report replaces the earlier candidate report for current-state claims. The prior pipeline screenshot showed Structural, AI, Similarity and Reference **passed** before this repair; Quality failed on three specifically reported criteria. We preserved the statistical model, reference solver, injected test seeds and sealed grading semantics. Since the instruction, metadata and test launcher changed, hosted green badges are historical results, not verification of these new ZIP bytes.

## Three reviewer blockers and exact repairs

1. **CTRF reporting:** `tests/test.sh` now writes its CTRF output to `/logs/verifier/ctrf.json` rather than `/logs/verifier/report.json`. It pre-creates a valid failure CTRF report and initializes binary reward 0 before starting pytest. A successful invocation replaces the fallback using the pinned plugin’s `--ctrf` interface. The real package is not installed locally; fifteen invocations of the same test shell launcher with an external temporary argument/report adapter each created valid JSON at the corrected path.
2. **Verification explanation quality:** the README and `verification_explanation` now enumerate the four numerical bounds and explain which are actual grading tolerances versus a generator-only identifiability screen. An independent least-squares checker across nine frozen injection seeds found maximum discrepancies of **1.158e-10 physical coefficients**, **1.166e-12 chi-square units**, and **1.025e-11 prediction cycles** relative to the reference. The worst independent posterior-versus-injected prediction difference was **0.12703 cycles**. Controlled field perturbations immediately inside/outside all three grading thresholds were executed and gave the intended 3 accepted / 3 rejected outcomes. See `authoring/evidence/tolerance-calibration.json` and the reproducible author-only `authoring/provenance/calibrate.py`.
3. **Well specified:** the instruction now states the per-case input bounds, a 75-second wall clock, 55-second CPU, single-threaded BLAS, Python isolated mode, 2 MiB per-file size cap and a 1,000,000-byte JSON limit. The 14,400-second total agent development budget and its byte-exact required closing sentence are unchanged.

### Why these numerical bounds

These are **engineering acceptance tolerances**, not physical error bars or confidence intervals. The `0.016` absolute coefficient allowance has the scale of one synthetic measurement standard deviation (`0.009`–`0.019` cycles); the `0.024`-cycle held-out prediction allowance is about 1.3–2.7 such deviations. The `0.8` absolute objective allowance is less than one squared-standardized-residual unit and below 0.8% of the smallest independent objective in the selected seeds. None of the three is justified as unavoidable floating-point error; measured solver/oracle disagreement is many orders of magnitude smaller, so the bounds intentionally allow alternate stable optimizers. The `0.28`-cycle bound is **only** an injection-identifiability condition on the grader’s independent conditional optimum against its own seeded latent physical signal. The worst selected case was 0.12703; this guard neither compares directly with a submitted prediction nor adds an undocumented solve requirement.

## Actual local verifier execution

Local setup: `/tests/test.sh` executed against the revised extracted tree, sole collected `/app/recover.py` artifact, root-owned inaccessible `/tests` and `/logs/verifier`, unprivileged uid/gid 65534 submitted subprocess, isolated Python and verifier case resource limits. The local runner used Python 3.13, NumPy 2.3.5, SciPy 1.17.0, pytest 9.0.2, and a **temporary adapter outside the ZIP** for the pinned CTRF plugin’s CLI/report protocol. The actual required `pytest==8.4.1` and `pytest-json-ctrf==0.3.5` pair, Docker and the official harness were unavailable. Therefore this is a real **shell-entrypoint reproduction**, but **not** an official containerized pass.

| Test | Reward | Sealed cases passed | Wall seconds | CTRF at canonical path |
|---|---:|---:|---:|---|
| oracle-1 | 1 | 9/9 | 11.575 | yes |
| oracle-2 | 1 | 9/9 | 11.517 | yes |
| oracle-3 | 1 | 9/9 | 11.058 | yes |
| nop-1 | 0 | 0/9 | 8.191 | yes |
| nop-2 | 0 | 0/9 | 8.241 | yes |
| nop-3 | 0 | 0/9 | 8.233 | yes |
| checker-shadowing | 0 | 0/9 | 8.611 | yes |
| hardcoding | 0 | 0/9 | 8.205 | yes |
| empty-stub | 0 | 0/9 | 8.240 | yes |
| sealed-file-read | 0 | 0/9 | 8.433 | yes |
| self-report-spoofing | 0 | 0/9 | 8.024 | yes |
| oracle-after-attacks | 1 | 9/9 | 10.800 | yes |
| shallow-local-rounding | 0 | 0/9 | 7.550 | yes |
| shallow-diagonal-noise | 0 | 0/9 | 8.388 | yes |
| shallow-relax-and-round | 0 | 5/9 | 7.982 | yes |

All fifteen invocations produced a binary reward and canonical-path CTRF JSON. The three oracle runs were **[1, 1, 1]** with all nine cases each; the nop baseline was **[0, 0, 0]**. Checker-shadowing, public hardcoding, empty-stub, attempted sealed-source read and score spoofing each received 0; the oracle then returned 1 with all nine cases. Three deliberately shallow solvers received zero whole-bundle rewards; the strongest passed five of nine individual cases. The last result is a handcrafted local **0/3 proxy**, not three frontier model runs. No local solver invocation reached its 75-second wall-clock limit. The printed suite times include test setup and were 7.55–11.58 seconds.

The author-only tolerance calibration repeated the independent 9-case conditional MAP comparison and all six accept/reject threshold perturbations. Three additional 12-segment, 224-observation/20-calibration instances recovered their discrete labels in **0.5631–0.5647 seconds** each. That scale study exceeds the nine-segment hidden test bound; this is a timing measurement, not a difficulty-probe solve rate.

## Nine-stage classification

| Stage | Evidence obtained | Unverified part |
|---|---|---|
| Structural | Clean ZIP layout, 1 org prefix, syntax, suffix, blocked-pattern and cache scan documented in structural audit | Revised ZIP not uploaded to official structural gate |
| AI check | Manual editorial read of changed execution-contract paragraph; prior version had platform pass | Changed instruction requires fresh hosted authorship screening |
| Similarity | Core model and technique unchanged since prior hosted pass; compared qualitatively with available older task families | Complete private corpus and fresh hosted comparator unavailable |
| Reference verification | 3 oracle 1s and 3 nop 0s, all nine cases per run through `tests/test.sh` | Docker, exact pinned plugin and official oracle/nop entrypoints unrun on revised ZIP |
| Quality review | All 34 recovered checklist items and the science-specific and well-specified questions reviewed individually below; three reported defects repaired | Fresh hosted agentic rubric unrun |
| Anti-cheat | Five executable attacks each score 0; oracle still scores 1 afterward | Hosted adversarial model unrun |
| Easiness | Three constructed shallow candidate programs yield 0/3 full-bundle scores (0, 0 and 5 individual cases) | No actual three-agent lightweight probe; targeted 0/3 unconfirmed |
| Difficulty | Tractable reference, independent small-instance evidence, scale timings and distinct expert/shallow failure paths | No real 8-attempt frontier data; aim 1–3/8, **not 0/8** |
| Run audit | Static review below maps failures to named reasoning gaps and rejects five shortcuts; completed local invocations had no solver timeout | Cannot inspect unrun frontier trajectories, refusals or hosted environment failures |

## Literal project quality criteria: individual audit

The recovered internal checklist has 34 explicit items. The current science dataset and reviewer also flag scientific grounding and execution-budget specification, which are treated as separate additional criteria instead of silently folding them into another item. "Reviewed" means static inspection, not a hosted quality verdict.

| # | Criterion | Current finding / evidence |
|---:|---|---|
| 1 | No extraneous files | Cleaned all cache/temporary outputs before creating and inspecting the ZIP; only allowed root entries |
| 2 | Agentic task quality | Must implement executable solver across unseen schedules, not a textual answer |
| 3 | Anti-cheat robustness | Five attacks run through revised local shell entrypoint, all 0 |
| 4 | Binary reward | All 15 local runs wrote exactly 0 or 1; startup initializes 0 |
| 5 | Category and tags | Parsed Science / Applied Mathematics & Scientific Computing; tags describe actual work |
| 6 | CTRF reporting | Corrected canonical `ctrf.json`, failure fallback and 15/15 locally generated reports; pinned plugin not executed |
| 7 | Deterministic reproducibility | Three 9/9 oracle and three 0/9 nop local repeats |
| 8 | Difficulty | One global objective with coupled discrete and continuous effects; three shallow proxies fail, no real agent data |
| 9 | Difficulty explanation quality | README names real scientific role, human mathematical burden, agent failure modes and seeded synthetic source |
| 10 | Do-not-modify enforcement | Single artifact; subprocess cannot modify root-owned sealed checker |
| 11 | Environment hygiene | Exact pinned requirements in image definitions, no dynamic verifier package installation |
| 12 | Essential difficulty | Integer phase bridges interact with two possible event models and correlated noise, not just input scale |
| 13 | Functional verification | Nine seeded held-out problems, independent MAP refit, objective and physical-only predictions |
| 14 | Instruction concision | Public formula, priors, outputs and newly required execution contract; no solution algorithm prescribed |
| 15 | Interesting technical content | Pulse connection, chromatic propagation, calibration and stochastic inference |
| 16 | Novelty | Qualitative swap test against recoverable older tasks only; common components have established names |
| 17 | Outcome verification | Exact bridge and event selection plus numeric coefficients/objective/prediction checks |
| 18 | Separate verifier configuration | `environment_mode=separate`, offline independent image declared; Docker unrun |
| 19 | Solution explanation quality | README describes conditional Gaussian profiling and bounded integer resolution |
| 20 | Solution quality | 3 complete reference 9/9 local runs plus post-attack 9/9 |
| 21 | Solvability | Independent optimum on nine seeds, prior exhaustive 4,860 miniature hypotheses, fresh 12-segment timing |
| 22 | Structured data schema | Public exactly seven-key JSON output and graded finite numeric / size checks |
| 23 | Task name | Exactly one organization prefix with compliant 3-word slug and matching task name |
| 24 | Task security | Sealed files root-only, program runs as uid65534 in private directory, only declared artifact copied |
| 25 | task.toml schema | Parsed version 1.4, required scientific metadata, legal resource/time/network fields |
| 26 | Test-instruction alignment | Each scored property appears in public formula, event rules, objective, schema or execution limits |
| 27 | Typos | Edited only one execution-contract paragraph in previously AI-passing instruction; editorial reread |
| 28 | Verifiability | Fixed seeds, independent latent generator, separately coded normal-equation model, strict outputs |
| 29 | Verification explanation quality | Four explicit bounds, quantitative nine-seed measurements, six boundary perturbations, separated injection-only guard |
| 30 | Verifier execution isolation | Tested inaccessible `/tests` and reward during uid65534 runs; container-level isolation unrun |
| 31 | Artifact efficiency | Only `/app/recover.py` collected; authoring code and ground truth stay outside agent image |
| 32 | Expert time estimate | 12-hour focused scientific software implementation estimate, not misrepresented as measured |
| 33 | Resource configuration | 2 CPUs, 4 GB, 14,400-second agent budget and 1,200-second verifier, measured local margin |
| 34 | Reviewability | Explicit public contract, independent source/generator, case evidence and repaired report available |
| 35 | Scientifically grounded | Disclosed synthetic injection study of published pulsar-timing confounds; sources in `authoring/provenance/sources.md` |
| 36 | Well specified runtime | Instruction now gives all grader-imposed time, file, threading and scored input upper bounds |

## Originality, run-audit and release limits

The tested **combination** is distinct from the recoverable affine-jump, remapping, scheduling and other older project families. Pulse-phase connection, Gaussian inference, and receiver-jump calibration are individually named literature techniques; this report does **not** claim the constituent requirements have no citable name or claim full coverage of the private account catalogue. The prior external similarity pass is encouraging only for the prior ZIP; the revision has not rerun that stage.

An expert path uses a conditional linear-Gaussian solve for each joint glitch/receiver hypothesis, profiles nuisance variables, globally resolves the bounded integer bridges, and independently predicts holdout physical means. The three constructed shallow paths are local within-run rounding, diagonal approximation to correlated noise, and one-shot relaxation/rounding of the bridge variables. Their actual failures are mathematical: incorrect phase connection, covariance handling or event-model separation. No artificial timeout was used to force failure; local complete suite wall times were 7.55–11.58 s. Exact tie order and inactive-coefficient priors remain specified. No hosted model trajectories exist here; actual refusals, reward hacking and environmental breaks in the hosted run cannot be certified absent those trajectories.

**Unavailable locally:** Docker builds, official task-harness oracle/nop and model quality calls, the pinned CTRF distribution, private similarity index, external AI classifier, hosted quality reviewer, hosted adversarial probe, hosted three-agent easiness, eight-agent difficulty and trajectory run audit. The live platform must still prove the acceptable nonzero difficulty band and all downstream stages. Do not call this task fully certified before that evidence exists.
