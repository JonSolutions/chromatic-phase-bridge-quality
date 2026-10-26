The timing group needs a phase-connected residual model before combining old and new receiver data. Some observing gaps can hide whole pulse turns, while receiver changes and propagation effects can imitate a spin event. Repair `/app/recover.py` so one global fit resolves those effects together.

Run it as `python /app/recover.py INPUT.json OUTPUT.json`. It must handle `/app/data/observations.json` and other inputs with the same schema. Only `/app/recover.py` is collected for grading, so keep every required helper in that file. Python 3.13, NumPy, and SciPy are installed.

The inputs are seeded synthetic timing residuals for an injection-recovery study, not telescope observations. They are already barycentered and linearized in pulse cycles. Each observation gives day `t`, frequency `freq_mhz`, receiver `backend` (0, 1, or 2), observing run `segment`, observing session `epoch`, residual `phase_cycles`, and independent uncertainty `sigma_cycles`. Segment numbers are contiguous from 0. The generative sign is `phase_cycles = physical_mean + bridge[segment] + Fourier_noise + epoch_offset + measurement_error`. Each unknown `bridge[s]` is an integer in `[-max_bridge, max_bridge]`, with `bridge[0]=0`. Rows sharing an `epoch` share the same session offset.

For an observation at time `t` and frequency `f`, let `x=(t-120)/120`, `d=(reference_freq_mhz/f)^2`, and `h=d^2`. The 15 physical coefficients, in order, are: constant, linear spin residual, quadratic spin residual, four dispersion-knot values, scattering amplitude, receiver-1 constant delay, receiver-1 chromatic delay, receiver-2 constant delay, receiver-2 chromatic delay, backend-2 step amplitude, glitch linear ramp, glitch quadratic ramp.

The physical mean is

`theta[0] + theta[1]*x + theta[2]*x*x + d*sum(theta[3+k]*hat[k](t), k=0..3) + theta[7]*h + (backend==1)*(theta[8]+theta[9]*d) + (backend==2)*(theta[10]+theta[11]*d + theta[12]*step(t)) + theta[13]*r + theta[14]*r*r`.

The four `hat` functions are the piecewise-linear nodal basis on `dm_knots_day`, with constant continuation at the ends. The first is 1 before knot 0 and falls linearly to 0 at knot 1. The last is 0 before knot 2 and rises linearly to 1 at knot 3. Each interior hat rises from 0 to 1 over its preceding knot interval, falls from 1 to 0 over its following interval, and is 0 elsewhere. Knots are strictly increasing.

There are two independent event choices. For the no-glitch hypothesis, set `r=0` and report `theta[13]=theta[14]=0`. Otherwise choose exactly one `g` from `glitch_candidates_day` and set `r=max(0,(t-g)/40)`; the glitch has no phase discontinuity at `g`. For the no-backend-step hypothesis, set `step(t)=0` and report `theta[12]=0`. Otherwise choose exactly one `s` from `backend2_step_candidates_day` and set `step(t)=1` only for backend 2 rows with `t>=s`.

A calibration scan contains `t`, `backend`, `freq_mhz`, `offset_cycles`, and `sigma_cycles`. Its mean contains only that receiver's constant and chromatic delay terms, plus the backend-2 step term when the selected step hypothesis is active and the scan is at or after its step day. Receiver 0 is the zero-delay reference. Calibration scans have no bridge, spin, dispersion, scattering, glitch, Fourier-noise, or session-offset term.

Observation noise also includes six shared Fourier coefficients: sine and cosine terms `sin(2*pi*j*t/240)` and `cos(2*pi*j*t/240)` for `j=1,2,3`, plus one offset for each distinct observation `epoch`. The 15 physical coefficients have independent Gaussian priors given by `prior_mean` and `prior_sd`. The six Fourier coefficients have independent zero-mean Gaussian priors with standard deviation `red_fourier_sd_cycles`. Session offsets have independent zero-mean Gaussian priors with standard deviation `epoch_jitter_sd_cycles`. Measurement errors and all priors are mutually independent. A coefficient disabled by a no-event hypothesis is fixed at zero and contributes no prior term to that hypothesis.

Find the bridge vector, glitch choice, backend-2 step choice, physical coefficients, Fourier coefficients, and session offsets that minimize the joint sum of squared standardized measurement residuals and squared standardized prior residuals. Add `glitch_penalty` once for a glitch hypothesis and `backend2_step_penalty` once for a backend-step hypothesis. These are model-selection penalties, not observations. Exact objective ties are broken by preferring no glitch, then the earliest glitch candidate; then no backend step, then the earliest backend-step candidate; then the lexicographically smallest complete bridge vector.

Write a UTF-8 JSON object to `OUTPUT.json` with exactly these keys:

- `case_id`: copy the input identifier unchanged.
- `bridge`: `segment_count` integers including the leading zero.
- `glitch_epoch_day`: `null` or one supplied glitch candidate day.
- `backend2_step_day`: `null` or one supplied backend-step candidate day.
- `coefficients`: the 15 fitted physical coefficients in the order above, all finite JSON numbers.
- `chi2_penalized`: the minimized joint objective including event penalties, as a finite JSON number.
- `predicted_cycles`: one finite number for each `prediction` row, in input order. Evaluate the physical mean only; do not include integer bridges, Fourier noise, or session offsets.

Use the supplied numeric precision without deliberate rounding. Create the output parent directory when needed. The output JSON must be smaller than 1,000,000 bytes.

For each scored input, expect 7 to 9 segments, no more than 166 observations, 20 calibration scans, and 10 prediction rows. The separate verifier executes your collected file with `python -I`, single-threaded BLAS, a 75-second wall-clock limit, a 55-second CPU limit, and a 2 MiB per-file size cap. Each case is a fresh process. Those limits are per case, not a total across all cases. The agent environment still has the full 14400-second development budget.

You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
