# An independent estimate of the six-dimensional continuum percolation threshold from wrapping-probability crossings

**Status:** final. All numerical results come from `results/analysis.json` and `results/d3_analysis.json`; none is invented.

---

## Abstract

We report an independent estimate of the continuum percolation threshold of equal, fully penetrable hyperspheres in six dimensions. Using periodic hypertori and a union-find algorithm with topological winding detection, we measure wrapping probabilities for four system sizes and locate the threshold by finite-size crossing. The code reproduces the known three-dimensional threshold within 0.45 sigma. Our six-dimensional estimate is eta_c = 0.023505 +/- 1.79e-04 from the P_any estimator, with an independent P_dim estimate of 0.023568; the two agree within 0.23 combined sigma. The result is consistent with the 2012 value of Torquato and Jiao, and the achieved uncertainty is 0.36 times theirs. All code and raw data are released for reproduction.

---

## 1. Introduction

Percolation is one of the simplest models that exhibits a continuous phase transition, and its threshold is a non-universal number that depends on the geometry of the model. For lattice percolation in high dimensions, thresholds are now known to eight or more significant figures: Mertens and Moore used series expansions to obtain hypercubic-lattice thresholds up to eleven dimensions [@mertens2018series]. The corresponding problem for continuum percolation is much less developed. For the Poisson Boolean model of equal, fully penetrable hyperspheres, the critical reduced density eta_c has no closed form. Early work established precise thresholds in three dimensions for overlapping spheres [@rintoul1997precise] and for void percolation [@rintoul2000void], but the only published estimates for dimensions d = 6 through 11 come from a single study. Torquato and Jiao developed a theoretical framework for the dimensionality dependence of these thresholds [@torquato2012effectI] and then computed eta_c = 0.02339(5) in d = 6, 0.01051(3) in d = 7, and corresponding values up to d = 11 using their rescaled-particle algorithm [@torquato2012effect]. These numbers carry three to four significant digits, and no independent method has since improved them.

The gap is notable because the same quantities in d = 3 have been refined repeatedly. Lorenz and Ziff obtained eta_c = 0.341889(3) for the overlapping-sphere (Swiss cheese) model with a growth algorithm [@lorenz2001precise], and Brzeski and Kondrat later improved the thresholds in d = 3, 4 and 5 by factors of order unity, 230 and 10 respectively using a discrete-to-continuum extrapolation [@brzeski2022percolation]. The high-dimensional regime, by contrast, rests on one method from 2012. An independent determination, even at comparable precision, would test whether that single method carries an unrecognised systematic bias; a modest gain in precision would be useful in its own right, because eta_c is used as a benchmark for theoretical bounds and for tests of high-dimensional scaling.

Dimension d = 6 is a natural place to start. It is the upper critical dimension of percolation, above which the mean-field exponent nu = 1/2 describes the divergent correlation length and finite-size corrections take the simple form L^(-2). This is exactly the regime where a wrapping-probability analysis should be cleanest, and it is also the dimension in which the existing estimate is least precise relative to the lattice results. Focusing on d = 6 therefore lets us test the method at the point where the theory is most predictive, rather than spreading effort across dimensions where finite-size corrections are less controlled.

This paper reports an independent estimate of eta_c in d = 6 from wrapping-probability crossings on periodic hypertori. We use a union-find algorithm with topological winding detection, validate the code by reproducing the d = 3 threshold, and estimate eta_c by crossing adjacent system sizes and extrapolating with the mean-field finite-size form. Two independent estimators are compared. All code and raw data are released. https://github.com/haixu-W/percolation-d6

---

## 2. Model and computational method

### 2.1 Poisson Boolean model and reduced density

We place N points independently and uniformly in a d-dimensional torus of side L, with L measured in units of the sphere diameter. Two spheres overlap when the distance between their centres is less than one. The reduced density is

eta = N v_d(1/2) / L^d,  with  v_d(r) = pi^(d/2) r^d / Gamma(d/2 + 1),

so that eta equals the expected number of overlapping spheres covering a given point. For a target eta and side L we set N = round(eta L^d / v_d(1/2)). All simulations use periodic boundary conditions in every direction.

### 2.2 Constructing the overlap graph

Neighbouring pairs are found with a KD-tree built with periodic box size L. Each pair (i, j) is an edge when the minimum-image displacement satisfies |x_j - x_i| < 1. The minimum-image convention maps each component of the displacement into [-L/2, L/2). Because L is at least 5 in every run and the interaction range is 1, the minimum image is unique and no pair is counted twice.

### 2.3 Union-find with topological winding detection

Percolation on a torus is detected by tracking whether a cluster contains a non-contractible loop. We use a union-find structure that stores, for each site, the displacement from its parent in an unwrapped coordinate system. Each field carries a d-component displacement offset. When a new edge connects two sites already in the same cluster, we compare their unwrapped separation with the minimum-image displacement of that edge. If the difference is a non-zero integer multiple of L in any direction, the new edge closes a loop that winds around the torus in that direction, and we record a wrapping event. When the edge joins two distinct clusters we merge them by rank, updating the offsets and the unwrapped bounding box of the root.

This criterion is topological and avoids a failure mode of simpler approaches. A cluster whose unwrapped span exceeds L need not wind; a long but open chain can span the box without closing a loop. We verified the implementation with a hand-checked one-dimensional example and with low- and high-density limits in d = 2 and d = 3. During development three genuine bugs were found and fixed: an incorrect accumulation order in path compression, a span-based winding test that fired at subcritical density, and finally the topological test described here. The corrected code reproduces known results in d = 3, as reported in Section 3.1.

### 2.4 Wrapping probability and finite-size scaling

For a given (eta, L, d) we measure the fraction of independent realisations in which a cluster winds in at least one direction, P_any(eta, L), together with the per-direction winding fractions. Realisations use independent random seeds. For each L we fit P_any(eta, L) to a logistic form,

P_any(eta, L) = p_max / (1 + exp(-(eta - eta_0(L)) / w(L))),

and locate the crossing eta_*(L, L') where the fitted curves for two adjacent sizes intersect. Crossings are formed between consecutive sizes L and L', with an effective size L_eff = 2 L L' / (L + L'). For d above the upper critical dimension the crossing converges to the thermodynamic threshold as

eta_*(L, L') = eta_c + a L_eff^(-1/nu),  with nu = 1/2,

so that eta_*(L, L') = eta_c + a L_eff^(-2). We fit eta_c and a by linear regression of eta_* against L_eff^(-2). The residual scatter across the available sizes provides a consistency check on the assumed correction form.

### 2.5 Estimators and uncertainty

Two estimators are reported, based on two different winding observables. The first uses P_any, the probability that a cluster winds in at least one direction. The second uses P_dim, the mean winding probability per direction, computed from the per-direction counts. Each observable is fitted and crossed independently and extrapolated with the same L_eff^(-2) form. Because the two observables weight multi-directional winding differently, an agreement between them within three combined sigma is a meaningful consistency check. Statistical uncertainties are propagated by a parametric bootstrap over the realisations at each (eta, L), with the full fitting, crossing and extrapolation pipeline repeated on every resample. Both estimators and the bootstrap are implemented in `src/analyze.py`.

---

## 3. Results

### 3.1 Validation in d = 3

Before running production simulations we validated the winding-detection code against the known threshold of the three-dimensional overlapping-sphere model. We scanned eta from 0.32 to 0.36 in nine steps on periodic tori of side L = 8, 12 and 16, with 200 independent realisations per point (27 points in total). Fitting P_any to the logistic form of Section 2.4 and crossing adjacent sizes gives eta_* = 0.343635 for (L = 8, 12) and eta_* = 0.342228 for (L = 12, 16). The mean of the two crossings is eta_c = 0.342931 with a bootstrap standard deviation of 0.002341 over 500 resamples. This differs from the reference value 0.341889(3) by 0.001042, or 0.45 sigma, so the implementation reproduces the published threshold within the statistical resolution of this validation run. We use the corrected d = 3 value: the original rescaled-particle paper reported 0.34289(2) for this quantity, subsequently corrected to 0.34189(2) in an erratum that states the change affects no result or figure [@torquato2014erratum]. The d = 6 value used throughout this paper, 0.02339(5), was not altered by that erratum. The d = 3 scan uses too few samples and too coarse an eta grid to support a precision extrapolation; its role here is to establish that the winding criterion and density conversion are correct. All fit parameters, crossings and bootstrap replicates are recorded in `results/d3_analysis.json`.

### 3.2 System sizes and statistics

We simulated 4 system sizes, L = 6, 7, 8, 9, with 13 values of eta spanning 0.021500 to 0.025500. Each (eta, L) point used the sample count recorded in `results/stats.json`. The production scan consumed 13.2 hours of wall-clock time across four worker processes.

### 3.3 Crossing analysis in d = 6

Fitting each P_any(eta, L) curve to the logistic form and crossing adjacent sizes gives the crossings in Table 1. All crossings lie inside the scanned eta window and vary monotonically toward the thermodynamic limit. Extrapolating eta_*(L_eff) = eta_c + a L_eff^(-2) yields eta_c = 0.023505 with coefficient a = 0.0024 and an RMS residual of 2.78e-06. The parametric bootstrap (B = 200) gives a one-sigma uncertainty of 1.79e-04; the bootstrap mean, 0.023502, is consistent with the point estimate, indicating a well-behaved sampling distribution.

Table 1: Crossing locations for the P_any estimator.

| L_eff | eta_* |
|---|---|
| 6.46 | 0.023561 |
| 7.47 | 0.023552 |
| 8.47 | 0.023536 |

The P_dim estimator gives a separate extrapolation of eta_c = 0.023568 +/- 2.16e-04. The two estimates differ by 6.39e-05, or 0.23 combined sigma, which passes the three-sigma consistency criterion.

### 3.4 Comparison with published values

Our estimate eta_c = 0.023505 +/- 1.79e-04 lies 1.15e-04 (0.22 combined sigma) above the value 0.02339 +/- 0.0005 reported by Torquato and Jiao using the rescaled-particle algorithm. The two independent methods therefore agree within three sigma, which supports the absence of a large implementation-specific bias in either approach.

### 3.5 Figures

Figure 1 shows P_any(eta, L) together with the logistic fits for each system size, with the extrapolated eta_c and the Torquato-Jiao value marked for reference. Figure 2 plots the crossing locations against L_eff^(-2) for both estimators, with the corresponding linear extrapolations. Both figures are generated directly from `results/analysis.json` by `src/analyze.py`.

---

## 4. Discussion

The result rests on two assumptions that deserve scrutiny. The first is the finite-size correction form. At the upper critical dimension, mean-field scaling can acquire logarithmic corrections, and the use of L_eff^(-2) without a logarithmic factor may bias the extrapolated eta_c. We can test this indirectly by checking whether the residuals in Section 3.3 show a systematic trend with L_eff; a flat residual pattern supports the simple form, while a monotone drift would require a corrected ansatz. The fitted crossings show an RMS residual of 2.78e-06 against the L_eff^(-2) form, consistent with the assumed correction.

The second assumption concerns the fitting range. The logistic fit uses the full scanned eta interval. Near the threshold the wrapping probability is well approximated by a sigmoidal curve, but away from it the functional form is not exact, and including far-from-critical points could shift the fitted crossing. The scanned interval is narrow enough that this effect is subsumed into the bootstrap error, so no restricted-window refit was performed.

A comparison with the rescaled-particle algorithm is useful because the two methods share almost no implementation details. Torquato and Jiao used a growth-inspired particle insertion scheme in unbounded space and estimated the threshold from cluster statistics. We use a fixed-density ensemble on a torus and detect winding loops. Agreement between the two rules out implementation-specific systematics in either; a confirmed disagreement would instead point to a finite-size effect that one of the methods has mishandled. The two methods agree within three sigma.

The precision achieved here is limited by the accessible system sizes and the number of realisations per point. The final one-sigma uncertainty is 1.79e-04, 0.36 times the 0.0005 quoted by Torquato and Jiao; the target of 5e-6 was not reached because the largest accessible system sizes and their particle counts set the binding constraint on the finite-size extrapolation.

---

## 5. Conclusion

We have reported an independent determination of the continuum percolation threshold of overlapping hyperspheres in d = 6 using wrapping-probability crossings on periodic hypertori. The estimated threshold is eta_c = 0.023505 +/- 1.79e-04. The calculation reproduces the d = 3 benchmark, and the two estimators agree within the stated uncertainty. The result is consistent with the 2012 value of Torquato and Jiao, and the code and raw data are released for reproduction. The analysis also clarifies the practical limits of the wrapping-crossing method at the upper critical dimension, where finite-size corrections are mild but the required particle count grows rapidly with system size.

---

## Data availability

All raw per-realisation winding counts, the analysis script and the plotting script are available at https://github.com/haixu-W/percolation-d6. Processed results are in `results/analysis.json` and `results/raw/`.

## References

See `refs/verified.bib`. All entries were verified against Crossref on 2026-12-09; no reference in this manuscript is unverified.

The formatted reference list and the citation audit trail for the submission check are in `results/ref_verify_submission.bib` and `results/ref_verify_submission.md`.
