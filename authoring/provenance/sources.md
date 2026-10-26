# Scientific grounding

This benchmark uses synthetic injections. It is not a claim that the simplified 15-parameter model is a production pulsar-timing package. The modeled confounders are taken from documented timing-analysis practice:

- Arzoumanian et al. (2015), *The NANOGrav Nine-year Data Set: Observations, Arrival Time Measurements, and Analysis of 37 Millisecond Pulsars*, arXiv:1505.07540. The paper describes instrumental-offset measurement, time-variable dispersion terms, frequency-dependent effects, and red timing noise in a long-baseline timing data set. https://arxiv.org/abs/1505.07540
- Alam et al. / NANOGrav (2020), *The NANOGrav 12.5-year Data Set: Wideband Timing of 47 Millisecond Pulsars*, arXiv:2005.06495. It uses simultaneous timing and dispersion-measure information from broadband observations and discusses frequency-dependent DM behavior. https://arxiv.org/abs/2005.06495
- Sosa Fiscella et al. (2023), *The NANOGrav 12.5-Year Data Set: Dispersion Measure Mis-Estimation with Varying Bandwidths*, arXiv:2307.13248. It shows that bandwidth-dependent chromatic effects can bias dispersion modeling and induce correlated timing offsets. https://arxiv.org/abs/2307.13248
- Dunn, Lower & Melatos (2021), *Effects of periodicity in observation scheduling on parameter estimation of pulsar glitches*, MNRAS 504, 3399. It documents cadence-induced aliases between spin frequency and glitch models and cases where distinct pulse-turn assignments remain consistent with the data. https://academic.oup.com/mnras/article/504/3/3399/6237515
- Vigeland & Vallisneri (2014), *Bayesian inference for pulsar-timing models*, MNRAS 440, 1446. It discusses prior information, correlated timing noise, and competing timing-model fits. https://academic.oup.com/mnras/article/440/2/1446/1023770

The task combines these documented ingredients into a controlled injection-recovery software validation problem so the ground truth is known independently of the submitted solver.
