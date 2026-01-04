# Research Framework: Rigorous Mathematical Formulations for Power Grid Resilience Analysis

**Dataset Scope:** 292,829 Incidents | 709 Substations | 1,040 Transmission Lines | 2015-2021 (2,557 days)
**Document Version:** 2.0 - Mathematically Rigorous Edition
**Purpose:** Transform observational anomalies into testable hypotheses with fully justified algorithmic solutions

---

# PART I: RANK 1 - EXTREME TEMPORAL CONCENTRATION (THE 99/1 RULE)

## 1.1 Observed Phenomenon

The analysis revealed that 68% of total Customer Minutes Interrupted (CMI) originates from only 23 Major Event Days (MEDs), representing 0.9% of the 2,557-day study period. This concentration ratio of approximately 75:1 (impact per MED day vs. normal day) far exceeds the classical Pareto 80/20 distribution typically observed in infrastructure failure systems.

**Key Statistics from Technical Report:**
- Total MEDs: 23 days
- MED CMI contribution: 68% of 7-year total
- Peak single-day event: October 2020 ice storm with 3,852 outages (13× baseline rate of ~114/day)
- When excluding MEDs: SAIDI drops from 1,203 min to 385 min (still 3.2× above 120 min target)

## 1.2 Research Questions

**Primary Research Question (RQ1):**
Can Major Event Days be predicted using only endogenous grid state variables (historical outage patterns, inter-failure times, rolling statistics) without exogenous weather data?

**Secondary Research Question (RQ1b):**
Do outage sequences exhibit "critical slowing down" - a dynamical systems phenomenon where variance and autocorrelation increase before phase transitions - prior to MEDs?

## 1.3 Hypothesis Development

### Hypothesis H1a: Critical Slowing Down Precursors
**Statement:** In the 1-7 days preceding a Major Event Day, the daily outage time series exhibits statistically significant increases in (a) rolling variance and (b) lag-1 autocorrelation, consistent with critical slowing down theory from complex systems science.

**Justification for This Hypothesis:**
Critical slowing down is a well-established phenomenon in dynamical systems theory (Scheffer et al., 2009, "Early-warning signals for critical transitions"). When a system approaches a tipping point, it becomes slower to recover from perturbations. Mathematically, this manifests as:
1. Increased variance: The system fluctuates more widely as it loses stability
2. Increased autocorrelation: Perturbations persist longer because recovery is slower

In power grid context, if the grid is approaching a state where small failures can cascade into major events, we would expect:
- Normal days: Failures are independent, quickly resolved, low autocorrelation
- Pre-MED days: Small failures begin to "linger" (higher autocorrelation), and daily counts become more volatile (higher variance)

This hypothesis is testable because we have daily outage counts for 2,557 days, and the 23 MEDs are known, allowing us to compare pre-MED windows against baseline periods.

### Hypothesis H1b: Self-Exciting Cascade Dynamics
**Statement:** Outage occurrences follow a Hawkes self-exciting point process, where each outage temporarily elevates the probability of subsequent outages. The excitation parameter α is significantly higher in the 24-48 hours preceding MEDs compared to normal periods.

**Justification for This Hypothesis:**
Hawkes processes (Hawkes, 1971) are the mathematically appropriate model for events where "successes breed successes" - each event increases the instantaneous rate of future events. In power grids:
- A failure at one substation may overload neighboring substations
- Crew resources become depleted, increasing Mean Time To Repair (MTTR) for subsequent failures
- Protective device operations create temporary vulnerabilities

Unlike Poisson processes (which assume independence), Hawkes processes explicitly model cascade dynamics. The technical report already documented dispersion ratio of 24.9 (variance/mean), which definitively rejects Poisson assumptions - this is exactly the signature of self-exciting processes.

## 1.4 Mathematical Formulation

### Problem 1.1: Critical Slowing Down Detection

**Formal Definition:**

Let N(t) denote the count of outages on day t, where t ∈ {1, 2, ..., T} and T = 2,557 days.

Define the binary MED indicator:
$$MED(t) = \begin{cases} 1 & \text{if day } t \text{ is a Major Event Day} \\ 0 & \text{otherwise} \end{cases}$$

For a sliding window of size w days (we will use w = 7), compute rolling statistics:

**Rolling Variance:**
$$\sigma^2(t) = \frac{1}{w-1} \sum_{i=t-w+1}^{t} (N(i) - \bar{N}_w(t))^2$$

where $\bar{N}_w(t) = \frac{1}{w} \sum_{i=t-w+1}^{t} N(i)$ is the rolling mean.

**Rolling Lag-1 Autocorrelation:**
$$\rho_1(t) = \frac{\sum_{i=t-w+2}^{t} (N(i) - \bar{N}_w(t))(N(i-1) - \bar{N}_w(t))}{\sum_{i=t-w+1}^{t} (N(i) - \bar{N}_w(t))^2}$$

**Hypothesis Test Construction:**

Define pre-MED windows: For each MED occurring on day $t_j$ (j = 1, ..., 23), extract the window $[t_j - k, t_j - 1]$ for lead time k ∈ {1, 3, 7} days.

Define control windows: For each day $t_c$ that is NOT within 14 days of any MED, extract the window $[t_c - k, t_c - 1]$.

**Test Statistic:**
$$\Delta_\sigma = \bar{\sigma}^2_{\text{pre-MED}} - \bar{\sigma}^2_{\text{control}}$$
$$\Delta_\rho = \bar{\rho}_{\text{pre-MED}} - \bar{\rho}_{\text{control}}$$

**Null Hypothesis:** $H_0: \Delta_\sigma \leq 0$ and $\Delta_\rho \leq 0$ (no early warning signal)
**Alternative:** $H_1: \Delta_\sigma > 0$ or $\Delta_\rho > 0$ (early warning signal exists)

**Statistical Test:** Permutation test with 10,000 iterations. Randomly permute MED labels among days, recompute Δ statistics, construct null distribution. Report one-sided p-value.

**Why This Formulation is Appropriate:**
1. We use non-parametric permutation test because the distribution of daily counts is highly overdispersed (not normal)
2. The window size w = 7 days is chosen because weekly patterns exist in outage data (Tuesday peak noted in executive summary), so we need at least 7 days to average out day-of-week effects
3. Lead times of 1, 3, 7 days test different "warning horizons" - utility operational planning occurs at these timescales

### Problem 1.2: Hawkes Process Cascade Model

**Formal Definition:**

Let $\{t_1, t_2, ..., t_n\}$ be the timestamps (in hours from study start) of all 292,829 outage events.

The Hawkes process intensity function is:
$$\lambda(t) = \mu + \sum_{t_i < t} \alpha \cdot e^{-\beta(t - t_i)}$$

Where:
- $\mu$ > 0: Background (exogenous) failure rate - failures due to random, uncorrelated causes
- $\alpha$ > 0: Excitation parameter - how much each event increases the instantaneous rate
- $\beta$ > 0: Decay parameter - how quickly the excitation effect fades
- The condition $\alpha < \beta$ ensures stationarity (no explosive growth)

**Interpretation of Parameters:**
- $\mu$: If we removed all cascade effects, this is the baseline Poisson rate. Expected value: ~3-5 events/hour based on 114/day baseline.
- $\alpha/\beta$: The "branching ratio" - average number of direct descendants per event. If α/β > 1, the process is explosive (unsustainable). For power grids, we expect α/β ∈ [0.3, 0.7] based on cascade studies in other critical infrastructure.
- $1/\beta$: The characteristic decay time of cascade effects. Expected: 2-6 hours based on typical MTTR from technical report (CAIDI = 643 min ≈ 10.7 hours, but many are shorter).

**Log-Likelihood Function:**

For parameter estimation, we maximize:
$$\mathcal{L}(\mu, \alpha, \beta) = \sum_{i=1}^{n} \log \lambda(t_i) - \int_0^T \lambda(s) \, ds$$

The integral term (compensator) has closed form:
$$\int_0^T \lambda(s) \, ds = \mu T + \frac{\alpha}{\beta} \sum_{i=1}^{n} \left(1 - e^{-\beta(T - t_i)}\right)$$

**Maximum Likelihood Estimation:**

The gradient with respect to parameters:
$$\frac{\partial \mathcal{L}}{\partial \mu} = \sum_{i=1}^{n} \frac{1}{\lambda(t_i)} - T$$

$$\frac{\partial \mathcal{L}}{\partial \alpha} = \sum_{i=1}^{n} \frac{1}{\lambda(t_i)} \sum_{j: t_j < t_i} e^{-\beta(t_i - t_j)} - \frac{1}{\beta} \sum_{i=1}^{n} \left(1 - e^{-\beta(T - t_i)}\right)$$

$$\frac{\partial \mathcal{L}}{\partial \beta} = \sum_{i=1}^{n} \frac{-\alpha}{\lambda(t_i)} \sum_{j: t_j < t_i} (t_i - t_j) e^{-\beta(t_i - t_j)} + \frac{\alpha}{\beta^2} \sum_{i=1}^{n} \left(1 - e^{-\beta(T - t_i)} - \frac{\beta(T-t_i)}{e^{\beta(T-t_i)}}\right)$$

Optimization via L-BFGS-B with constraints: $\mu, \alpha, \beta \in (0.001, 100)$, $\alpha < \beta$.

**Why Hawkes Process is the Correct Model:**
1. **Theoretical justification**: Hawkes processes are the canonical model for self-exciting phenomena. They have been validated for earthquake aftershocks (ETAS model), crime contagion, financial order flow, and social media virality.
2. **Empirical justification**: The dispersion ratio of 24.9 in this dataset is too high for Poisson but consistent with Hawkes. If events were independent, dispersion would be ~1.0.
3. **Mechanistic justification**: Power grid failures have known cascade mechanisms - overloads from redirected power flow, crew resource depletion, protective device coordination failures. These create temporal clustering.
4. **Falsifiability**: If the fitted α is not significantly different from zero, the hypothesis is rejected and cascades are not present in the data.

## 1.5 Algorithm 1: MED Prediction via Critical Slowing Down Indicators

### Algorithm Specification

**Input:**
- Daily outage count sequence: $\mathbf{N} = [N(1), N(2), ..., N(T)]$ where T = 2,557
- Known MED days: $\mathcal{M} = \{t_1^{MED}, t_2^{MED}, ..., t_{23}^{MED}\}$
- Window size: w = 7 days
- Lead times to test: $\mathbf{k} = [1, 3, 7]$ days

**Output:**
- For each lead time k: p-value for increased variance, p-value for increased autocorrelation
- Binary classifier: P(MED tomorrow | today's rolling statistics)
- Receiver Operating Characteristic (ROC) curve with Area Under Curve (AUC)

**Algorithm Steps:**

```
Step 1: Compute Rolling Statistics
For t = w to T:
    N_window = [N(t-w+1), N(t-w+2), ..., N(t)]
    mean_t = sum(N_window) / w
    variance_t = sum((N_window - mean_t)^2) / (w-1)
    
    # Autocorrelation at lag 1
    numerator = sum((N_window[1:] - mean_t) * (N_window[:-1] - mean_t))
    denominator = sum((N_window - mean_t)^2)
    autocorr_t = numerator / denominator if denominator > 0 else 0
    
    Store: Variance[t] = variance_t, AutoCorr[t] = autocorr_t

Step 2: Extract Pre-MED and Control Windows
For each lead time k in [1, 3, 7]:
    pre_MED_variance = []
    pre_MED_autocorr = []
    
    For each MED day m in M:
        If m - k >= w:  # Ensure we have full rolling window
            pre_MED_variance.append(Variance[m - k])
            pre_MED_autocorr.append(AutoCorr[m - k])
    
    control_variance = []
    control_autocorr = []
    
    For t = w to T:
        If t is not within 14 days of any MED:
            control_variance.append(Variance[t])
            control_autocorr.append(AutoCorr[t])
    
    # Observed difference
    delta_var_obs = mean(pre_MED_variance) - mean(control_variance)
    delta_ac_obs = mean(pre_MED_autocorr) - mean(control_autocorr)

Step 3: Permutation Test for Statistical Significance
For i = 1 to 10,000:
    # Randomly select 23 days as "fake MEDs"
    fake_MEDs = random_sample(range(w+k, T), size=23)
    
    fake_pre_MED_variance = [Variance[m - k] for m in fake_MEDs]
    delta_var_perm[i] = mean(fake_pre_MED_variance) - mean(control_variance)
    
    # Similarly for autocorrelation
    fake_pre_MED_autocorr = [AutoCorr[m - k] for m in fake_MEDs]
    delta_ac_perm[i] = mean(fake_pre_MED_autocorr) - mean(control_autocorr)

p_value_variance = sum(delta_var_perm >= delta_var_obs) / 10000
p_value_autocorr = sum(delta_ac_perm >= delta_ac_obs) / 10000

Step 4: Build Predictive Classifier
Feature matrix X: For each day t from w to T-1:
    X[t] = [Variance[t], AutoCorr[t], N(t), N(t-1), ..., N(t-6)]
    
Target vector y:
    y[t] = 1 if (t+1) is a MED, else 0

Train/Test Split:
    Training: t in [w, 1800] (approximately first 5 years)
    Testing: t in [1801, T-1] (last 2 years)

Model: Logistic Regression with L2 regularization
    P(MED_{t+1} = 1 | X[t]) = sigmoid(beta_0 + beta^T X[t])
    
    Regularization: lambda * ||beta||^2 (prevents overfitting on rare events)
    
    Class weight balancing: weight(class=1) = (T - 23) / 23 ≈ 110
    (addresses severe class imbalance - MEDs are 0.9% of days)

Step 5: Evaluate Classifier
On test set:
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # ROC Curve
    For threshold in [0, 0.01, 0.02, ..., 1]:
        y_pred = y_pred_proba >= threshold
        TPR = sum((y_pred == 1) & (y_test == 1)) / sum(y_test == 1)
        FPR = sum((y_pred == 1) & (y_test == 0)) / sum(y_test == 0)
        Plot (FPR, TPR)
    
    AUC = area under ROC curve (trapezoidal integration)
    
Output:
    - p-values for early warning signals
    - Classifier coefficients (which features matter)
    - AUC (if AUC > 0.7, classifier has predictive power; if AUC ≈ 0.5, no better than random)
```

**Why This Algorithm Design:**
1. **Permutation test** is necessary because daily outage counts are not normally distributed, so parametric t-tests would be invalid
2. **Class-weighted logistic regression** handles the extreme imbalance (23 positives vs. 2,534 negatives) without requiring synthetic data generation
3. **Temporal train/test split** ensures we test on truly "future" data, simulating real-world deployment
4. **Multiple lead times** (1, 3, 7 days) allow us to determine the optimal warning horizon

**Expected Results:**
If critical slowing down is present, we expect:
- p-value for variance < 0.05 at lead time 3-7 days
- p-value for autocorrelation < 0.05 at lead time 1-3 days
- AUC > 0.65 (meaningful improvement over random baseline of 0.5)

If these expectations are NOT met, the hypothesis is falsified, and MEDs are likely driven by exogenous factors (weather) rather than endogenous grid dynamics.

## 1.6 Algorithm 2: Hawkes Process Parameter Estimation and Cascade Analysis

### Algorithm Specification

**Input:**
- Event timestamps: $\{t_1, t_2, ..., t_n\}$ where n = 292,829, measured in hours from study start
- Total observation period: T = 2,557 × 24 = 61,368 hours

**Output:**
- Maximum likelihood estimates: $(\hat{\mu}, \hat{\alpha}, \hat{\beta})$
- 95% confidence intervals via bootstrap
- Branching ratio: $\hat{\alpha}/\hat{\beta}$ (cascade intensity measure)
- Comparison of parameters in pre-MED vs. normal periods

**Mathematical Foundation:**

The log-likelihood is:
$$\mathcal{L}(\theta) = \sum_{i=1}^{n} \log \lambda(t_i; \theta) - \int_0^T \lambda(s; \theta) \, ds$$

where $\theta = (\mu, \alpha, \beta)$ and $\lambda(t; \theta) = \mu + \sum_{j: t_j < t} \alpha e^{-\beta(t - t_j)}$.

**Algorithm Steps:**

```
Step 1: Data Preprocessing
Convert all timestamps to continuous hours from study start:
    t_hours[i] = (event_i date - start_date).total_seconds() / 3600

Sort events chronologically:
    t_hours = sorted(t_hours)

Define observation window:
    T_total = max(t_hours) + 1  # Total hours

Step 2: Efficient Intensity Computation
# Direct computation of λ(t_i) is O(n²) which is too slow for n=292,829
# Use recursive formulation for efficiency

For i = 1 to n:
    If i == 1:
        R[i] = 0  # No prior events
    Else:
        R[i] = exp(-beta * (t[i] - t[i-1])) * (1 + R[i-1])
    
    lambda[i] = mu + alpha * R[i]

This recursive form computes all intensities in O(n) time.

Step 3: Log-Likelihood Function
Define function LogLik(mu, alpha, beta):
    # Compute intensities recursively
    R = zeros(n)
    for i in 1 to n:
        if i == 1:
            R[i] = 0
        else:
            R[i] = exp(-beta * (t[i] - t[i-1])) * (1 + R[i-1])
        lambda[i] = mu + alpha * R[i]
    
    # Log-likelihood term 1: sum of log intensities
    LL1 = sum(log(lambda))
    
    # Log-likelihood term 2: compensator integral (closed form)
    LL2 = mu * T_total + (alpha / beta) * sum(1 - exp(-beta * (T_total - t)))
    
    Return LL1 - LL2

Step 4: Maximum Likelihood Estimation
Use numerical optimization with constraints:
    
    Initial values:
        mu_init = n / T_total  # Naive rate estimate
        alpha_init = 0.5
        beta_init = 1.0
    
    Bounds:
        mu in [0.001, 10 * mu_init]
        alpha in [0.001, 5]
        beta in [0.01, 10]
    
    Constraint:
        alpha < beta  # Stationarity condition
    
    Optimizer: L-BFGS-B (gradient-based, handles bounds)
    
    theta_hat = argmax LogLik(mu, alpha, beta)

Step 5: Bootstrap Confidence Intervals
For b = 1 to 1000:
    # Resample events with replacement
    sample_indices = random_choice(range(n), size=n, replace=True)
    t_bootstrap = sorted([t_hours[i] for i in sample_indices])
    
    # Re-estimate parameters on bootstrap sample
    theta_boot[b] = argmax LogLik(mu, alpha, beta; data=t_bootstrap)

For each parameter p in {mu, alpha, beta}:
    CI_lower[p] = percentile(theta_boot[:, p], 2.5)
    CI_upper[p] = percentile(theta_boot[:, p], 97.5)

Step 6: Pre-MED vs. Normal Period Comparison
Define periods:
    Pre_MED_hours = union of [t_m - 48, t_m] for each MED day t_m
    Normal_hours = all other hours

Extract events in each period:
    events_preMED = [t for t in t_hours if t falls in Pre_MED_hours]
    events_normal = [t for t in t_hours if t falls in Normal_hours]

Fit Hawkes model separately to each subset:
    theta_preMED = fit_hawkes(events_preMED)
    theta_normal = fit_hawkes(events_normal)

Statistical test for difference:
    Null: alpha_preMED = alpha_normal
    
    Test statistic: Z = (alpha_preMED - alpha_normal) / sqrt(SE_preMED^2 + SE_normal^2)
    
    where SE = bootstrap standard error
    
    p-value = 2 * (1 - Phi(|Z|))  # Two-sided test

Output:
    - Global estimates: (mu_hat, alpha_hat, beta_hat) with 95% CIs
    - Branching ratio: alpha_hat / beta_hat
    - Period comparison: alpha_preMED vs alpha_normal, p-value
```

**Interpretation Guide:**

| Parameter | Physical Meaning | Expected Range | Interpretation |
|-----------|------------------|----------------|----------------|
| μ | Background exogenous failure rate (per hour) | 3-6 | ~70-140 failures/day from random causes |
| α | Cascade excitation strength | 0.3-0.8 | Each failure temporarily increases rate |
| β | Decay rate of excitation (per hour) | 0.5-2.0 | Cascade effect halves every ln(2)/β hours |
| α/β | Branching ratio | 0.3-0.7 | Average cascade children per initiating event |

**Validation Criteria:**
1. **Convergence check**: Optimizer should converge with gradient norm < 1e-6
2. **Residual analysis**: Transform inter-event times to "residual process" - if model is correct, residuals should be Poisson(1)
3. **Goodness-of-fit**: Kolmogorov-Smirnov test on residual process
4. **Cross-validation**: Fit on 2015-2019, evaluate log-likelihood on 2020-2021

**Why This Algorithm is Rigorous:**
1. We use the exact log-likelihood function, not approximations
2. The recursive intensity computation is mathematically equivalent to the full sum but computationally efficient
3. Bootstrap confidence intervals are non-parametric and valid for any distribution shape
4. Period comparison uses proper hypothesis testing with multiple-testing-aware interpretation

---

# PART II: RANK 2 - EQUIPMENT-CAUSE CHI-SQUARE PARADOX

## 2.1 Observed Phenomenon

The chi-square test for independence between Equipment Type and Cause Category yields χ² = 292,483 with p < 0.001, suggesting a highly significant association. However, Cramér's V = 0.28, indicating only moderate effect size. This means 72% of variance in the equipment-cause relationship remains unexplained.

**Statistical Context:**
With n = 292,829 observations, almost any association will achieve p < 0.001 due to massive sample size. The meaningful measure is effect size (Cramér's V), not p-value.

## 2.2 Research Question

**RQ2:** What latent factors explain the 72% unexplained variance in equipment-cause associations, and can we identify "failure modes" that transcend simple equipment-cause pairs?

## 2.3 Hypothesis

**H2:** Equipment-cause associations reflect underlying "failure modes" that combine equipment susceptibility, temporal context, and spatial factors. These latent failure modes will have higher predictive power for CMI than raw cause codes.

**Justification:**
The current cause taxonomy (45 categories) may be too fine-grained or may conflate mechanistically distinct failure processes. For example:
- "Lightning" hitting an overhead line vs. a transformer may have different consequences
- "Deterioration" at a 30-year-old substation vs. a 10-year-old one represents different processes
- "Unknown" causes in rural night-time settings likely differ from urban daytime unknowns

Latent factor models (like Singular Value Decomposition) can uncover hidden structure where certain equipment-cause combinations cluster together.

## 2.4 Mathematical Formulation

### Problem 2.1: Latent Failure Mode Discovery via Correspondence Analysis

**Formal Setup:**

Let C be the contingency table where:
- Rows: e = 1, ..., E equipment types (E = 12)
- Columns: c = 1, ..., K cause categories (K = 45)
- Cell values: $C_{e,c}$ = count of events with equipment e and cause c

Total: $n = \sum_{e,c} C_{e,c} = 292,829$

Row sums: $r_e = \sum_c C_{e,c}$ (total events per equipment type)
Column sums: $c_c = \sum_e C_{e,c}$ (total events per cause)

**Correspondence Analysis Transformation:**

Define the standardized residuals matrix:
$$S_{e,c} = \frac{C_{e,c} - \frac{r_e \cdot c_c}{n}}{\sqrt{\frac{r_e \cdot c_c}{n}}}$$

This matrix S captures how much each cell deviates from the expected count under independence.

Perform Singular Value Decomposition on the standardized matrix:
$$S = U \Sigma V^T$$

Where:
- U is E × E orthogonal matrix (equipment loadings)
- Σ is diagonal matrix of singular values $\sigma_1 \geq \sigma_2 \geq ... \geq \sigma_{\min(E,K)}$
- V is K × K orthogonal matrix (cause loadings)

**Dimensionality Reduction:**

The proportion of inertia (variance) explained by dimension d is:
$$\text{Inertia}_d = \frac{\sigma_d^2}{\sum_i \sigma_i^2}$$

Select k dimensions such that cumulative inertia > 80%:
$$k^* = \min \left\{ k : \sum_{d=1}^{k} \text{Inertia}_d > 0.80 \right\}$$

**Latent Factor Scores:**

Equipment factor scores: $F^{(E)} = U_{:,1:k} \cdot \Sigma_{1:k,1:k}$
Cause factor scores: $F^{(C)} = V_{:,1:k} \cdot \Sigma_{1:k,1:k}$

These k-dimensional representations capture the "essence" of each equipment type and cause.

**Why Correspondence Analysis is Correct:**
1. It is specifically designed for categorical contingency tables (unlike PCA which assumes continuous data)
2. It uses chi-square distance, which is appropriate for count data
3. The decomposition directly relates to the chi-square statistic: $\chi^2 = n \cdot \sum_d \sigma_d^2$
4. It provides a "biplot" interpretation where equipment and causes can be visualized in the same space

## 2.5 Algorithm 3: Latent Failure Mode Discovery

**Input:**
- Contingency table C: dimension (12 equipment types) × (45 causes)
- Minimum variance threshold: θ = 0.80 (explain 80% of variance)

**Output:**
- Number of latent factors k
- Equipment factor loadings matrix (12 × k)
- Cause factor loadings matrix (45 × k)
- Interpretation of each factor as a "failure mode"

**Algorithm Steps:**

```
Step 1: Construct Correspondence Analysis Matrix
Compute marginals:
    row_sums = sum(C, axis=1)  # Shape: (12,)
    col_sums = sum(C, axis=0)  # Shape: (45,)
    n_total = sum(C)

Compute expected frequencies under independence:
    E[e,c] = (row_sums[e] * col_sums[c]) / n_total

Compute standardized residuals:
    S[e,c] = (C[e,c] - E[e,c]) / sqrt(E[e,c])

Step 2: Singular Value Decomposition
Compute SVD of S:
    U, sigma, Vt = SVD(S)

Compute inertia (variance explained) per dimension:
    total_inertia = sum(sigma^2)
    inertia_prop[d] = sigma[d]^2 / total_inertia

Step 3: Select Number of Factors
Cumulative inertia:
    cum_inertia[d] = sum(inertia_prop[0:d])

Find k* such that cum_inertia[k*] >= 0.80:
    k_star = argmin{d : cum_inertia[d] >= 0.80}

Report:
    "k* = {k_star} dimensions explain {cum_inertia[k_star]*100}% of variance"
    "Remaining {(1 - cum_inertia[k_star])*100}% is noise/random variation"

Step 4: Extract Factor Scores
Equipment scores (principal coordinates):
    F_equipment = U[:, 0:k_star] @ diag(sigma[0:k_star])  # Shape: (12, k_star)

Cause scores (principal coordinates):
    F_cause = V[:, 0:k_star] @ diag(sigma[0:k_star])  # Shape: (45, k_star)

Step 5: Interpret Each Factor
For each factor d = 1 to k_star:
    
    # Top equipment contributors (positive loading)
    equip_pos = argsort(F_equipment[:, d], descending=True)[0:3]
    print(f"Factor {d} equipment (positive): {equip_pos}")
    
    # Top equipment contributors (negative loading)
    equip_neg = argsort(F_equipment[:, d], ascending=True)[0:3]
    print(f"Factor {d} equipment (negative): {equip_neg}")
    
    # Top cause contributors (positive loading)
    cause_pos = argsort(F_cause[:, d], descending=True)[0:5]
    print(f"Factor {d} causes (positive): {cause_pos}")
    
    # Top cause contributors (negative loading)
    cause_neg = argsort(F_cause[:, d], ascending=True)[0:5]
    print(f"Factor {d} causes (negative): {cause_neg}")
    
    # Name factor based on dominant pattern
    # Example: If Overhead Line (+), Lightning (+) → "Weather-Exposure Mode"

Step 6: Validate Predictive Power
For each event i with equipment_type[i] and cause[i]:
    
    # Compute factor scores for this event
    equip_idx = equipment_type[i]
    cause_idx = cause[i]
    
    event_factors[i] = F_equipment[equip_idx, :] + F_cause[cause_idx, :]

Build regression model:
    log(CMI + 1) ~ event_factors + customers_affected
    
Compare R² to baseline:
    Baseline: log(CMI + 1) ~ equipment_type (categorical) + cause (categorical)
    
If factor model R² is similar to baseline but with k_star << 45 predictors:
    Conclusion: Factors successfully compress the cause dimension

Output Statistics:
    - k_star: Number of meaningful factors
    - Inertia explained: Percentage of chi-square statistic captured
    - Factor interpretations: Named failure modes with top contributors
    - Model comparison: R² with factors vs. R² with raw categories
```

**Expected Results:**
Based on Cramér's V = 0.28, we expect:
- About 3-5 dominant factors will explain >80% of the association
- Factor 1 likely captures "Environmental" (Overhead + Lightning/Trees)
- Factor 2 likely captures "Age-Related" (Transformer/Cable + Deterioration)
- Factor 3 likely captures "External Damage" (Underground + Dig-In)

**Why This Algorithm is Convincing:**
1. The math directly derives from chi-square decomposition - it's not arbitrary
2. The interpretation step requires human judgment but is constrained by the data
3. The validation step uses held-out CMI prediction to objectively test if factors are meaningful
4. The dimensionality reduction is data-driven (80% threshold), not arbitrarily chosen

---

# PART III: RANK 3 - RURAL-URBAN "UNKNOWN" CAUSE GAP

## 3.1 Observed Phenomenon

"Unknown" causes are not uniformly distributed:
- Rural substations: 14.2% unknown rate
- Urban substations: 6.1% unknown rate
- Night events: 12.8% unknown
- Day events: 7.1% unknown
- Weekend: 10.9% unknown
- Weekday: 8.4% unknown

This 2.3× rural-urban gap suggests systematic diagnostic failure, not random measurement error.

## 3.2 Research Question

**RQ3:** Can we probabilistically impute the true cause for "Unknown" events using spatiotemporal patterns from known-cause events?

## 3.3 Hypothesis

**H3:** "Unknown" events in rural/night settings have temporal and duration signatures similar to specific known causes (likely "Animal Contact" or "Lightning" - both cause transient faults that auto-restore).

**Justification:**
The technical report notes that 23% of substations lack digital fault recorders, and 85% of "Unknowns" are suspected transient faults. Transient faults:
- Have short duration (auto-restore via recloser operation)
- Common causes: Animal contact (dawn/dusk), Lightning (afternoon), Vegetation contact (wind)
- Leave no physical evidence for crew investigation

If this hypothesis is correct, "Unknown" events should cluster with known short-duration events in feature space.

## 3.4 Mathematical Formulation

### Problem 3.1: Bayesian Cause Imputation

**Formal Setup:**

Let each event i be characterized by feature vector $\mathbf{x}_i$ including:
- Hour of day: $h_i \in \{0, 1, ..., 23\}$ (encoded as sin/cos for circularity)
- Day of year: $d_i \in \{1, ..., 365\}$ (encoded as sin/cos)
- Duration: $D_i$ (minutes, log-transformed)
- Location: $(lat_i, lon_i)$
- Equipment type: categorical
- Voltage level: categorical

For events with known cause, we observe $c_i \in \{1, ..., 45\}$.
For "Unknown" events, $c_i$ is missing.

**Bayesian Imputation:**

For each unknown event i, compute posterior probability of each cause:
$$P(c_i = c | \mathbf{x}_i) = \frac{P(\mathbf{x}_i | c_i = c) \cdot P(c_i = c)}{P(\mathbf{x}_i)}$$

Where:
- $P(c_i = c)$: Prior probability of cause c (from overall cause distribution)
- $P(\mathbf{x}_i | c_i = c)$: Likelihood of observing features $\mathbf{x}_i$ given cause c
- $P(\mathbf{x}_i)$: Normalizing constant = $\sum_c P(\mathbf{x}_i | c_i = c) \cdot P(c_i = c)$

**Likelihood Estimation:**

For each cause c, estimate the conditional distribution of features from known-cause events:

Option A: Kernel Density Estimation (non-parametric)
$$\hat{P}(\mathbf{x} | c) = \frac{1}{n_c \cdot h^d} \sum_{j: c_j = c} K\left(\frac{\mathbf{x} - \mathbf{x}_j}{h}\right)$$

where K is a Gaussian kernel, h is bandwidth (selected via cross-validation), d is dimension.

Option B: Gaussian Mixture Model (semi-parametric)
$$\hat{P}(\mathbf{x} | c) = \sum_{m=1}^{M} \pi_{c,m} \cdot \mathcal{N}(\mathbf{x}; \mu_{c,m}, \Sigma_{c,m})$$

where M components per cause are fitted via EM algorithm.

**We choose Option B because:**
1. KDE suffers "curse of dimensionality" for d > 5
2. GMM provides interpretable cluster centers
3. GMM handles mixed continuous/categorical via dummy encoding

## 3.5 Algorithm 4: Unknown Cause Imputation

**Input:**
- Known-cause events: $\{(\mathbf{x}_i, c_i)\}_{i=1}^{n_{known}}$ where $n_{known} = 292,829 - 27,233 = 265,596$
- Unknown-cause events: $\{(\mathbf{x}_j)\}_{j=1}^{n_{unknown}}$ where $n_{unknown} = 27,233$
- Number of GMM components per cause: M = 3 (selected via BIC)

**Output:**
- For each unknown event j: probability vector $P(c | \mathbf{x}_j)$ over 45 causes
- Maximum a posteriori (MAP) imputed cause: $\hat{c}_j = \arg\max_c P(c | \mathbf{x}_j)$
- Uncertainty flag: True if max probability < 0.4 (low confidence)

**Algorithm Steps:**

```
Step 1: Feature Engineering
For each event i (known or unknown):
    
    # Circular encoding of hour (preserves 23:00 → 00:00 proximity)
    hour_sin = sin(2 * pi * hour / 24)
    hour_cos = cos(2 * pi * hour / 24)
    
    # Circular encoding of day-of-year
    doy_sin = sin(2 * pi * day_of_year / 365)
    doy_cos = cos(2 * pi * day_of_year / 365)
    
    # Log-transform duration (right-skewed)
    log_duration = log(duration_minutes + 1)
    
    # Binary indicators
    is_night = 1 if hour in [22, 23, 0, 1, 2, 3, 4, 5] else 0
    is_weekend = 1 if day_of_week in [5, 6] else 0
    
    # Standardized coordinates (z-score)
    lat_std = (latitude - mean_lat) / std_lat
    lon_std = (longitude - mean_lon) / std_lon
    
    # One-hot encode equipment type (12 categories → 11 dummies)
    equipment_dummies = one_hot(equipment_type)
    
    # One-hot encode voltage level
    voltage_dummies = one_hot(voltage_level)
    
    Feature vector:
    x[i] = [hour_sin, hour_cos, doy_sin, doy_cos, log_duration,
            is_night, is_weekend, lat_std, lon_std,
            equipment_dummies, voltage_dummies]

Step 2: Fit Gaussian Mixture Model for Each Cause
For each cause c in 1 to 45:
    
    # Extract known events with this cause
    X_c = {x[i] : c[i] = c}
    n_c = len(X_c)
    
    If n_c < 50:
        # Too few events - use single Gaussian
        GMM[c] = GaussianMixture(n_components=1, covariance_type='full')
    Else:
        # Use 3 components, selected via BIC on prior analysis
        GMM[c] = GaussianMixture(n_components=3, covariance_type='full')
    
    GMM[c].fit(X_c)
    
    # Store prior probability
    prior[c] = n_c / n_known

Step 3: Compute Posterior Probabilities for Unknown Events
For each unknown event j:
    
    likelihoods = zeros(45)
    
    For each cause c in 1 to 45:
        likelihoods[c] = GMM[c].score_samples(x[j].reshape(1, -1))
        # score_samples returns log-likelihood, so exponentiate
        likelihoods[c] = exp(likelihoods[c])
    
    # Bayes rule
    numerator = likelihoods * prior
    posterior[j] = numerator / sum(numerator)
    
    # MAP estimate
    imputed_cause[j] = argmax(posterior[j])
    max_prob[j] = max(posterior[j])
    
    # Uncertainty flag
    uncertain[j] = (max_prob[j] < 0.4)

Step 4: Cross-Validation on Known Events
To validate imputation accuracy:

    # Split known events
    train_known, test_known = train_test_split(known_events, test_size=0.2)
    
    # Pretend test_known are "unknown" - hide their causes
    
    # Fit GMMs on train_known only
    For each cause c:
        GMM_cv[c].fit(X_train_known[c_train == c])
    
    # Impute causes for test_known
    For each event j in test_known:
        imputed = argmax(posterior(x[j], GMMs_cv, priors_cv))
        true = c[j]
        
    # Compute accuracy
    accuracy = sum(imputed == true) / len(test_known)
    
    # Compute weighted F1 (handles class imbalance)
    f1 = f1_score(true, imputed, average='weighted')

Step 5: Analyze Imputation Results
Distribution of imputed causes for unknowns:
    imputed_dist = value_counts(imputed_cause) / n_unknown

Compare to known-cause distribution:
    known_dist = value_counts(c_known) / n_known

Chi-square test:
    H0: Imputed unknowns have same cause distribution as known events
    chi2_stat = sum((imputed_dist - known_dist)^2 / known_dist) * n_unknown
    p_value = 1 - chi2.cdf(chi2_stat, df=44)
    
If p_value < 0.05:
    "Unknown events have different cause composition - suggests diagnostic bias"

Specific hypothesis test for transient faults:
    transient_causes = ['Lightning', 'Animal Contact', 'Trees:Grow In', 'Wind']
    
    P_transient_known = sum(known_dist[c] for c in transient_causes)
    P_transient_imputed = sum(imputed_dist[c] for c in transient_causes)
    
    z_stat = (P_transient_imputed - P_transient_known) / 
             sqrt(P_transient_known * (1 - P_transient_known) / n_unknown)
    
    If z_stat > 1.96:
        "Unknown events are enriched for transient fault causes (p < 0.05)"

Output:
    - Cross-validation accuracy and F1 score
    - Imputed cause distribution
    - Statistical tests for composition differences
    - List of high-confidence imputations (max_prob > 0.6)
    - List of genuinely unclassifiable events (max_prob < 0.3)
```

**Validation Metrics:**
- Cross-validation accuracy: Expected 55-70% (since some causes have similar features)
- F1 score (weighted): Expected 0.50-0.65
- Transient enrichment: If hypothesis is correct, z > 2.0

**Why This Algorithm is Rigorous:**
1. Bayesian framework provides principled uncertainty quantification
2. GMM handles multimodal distributions within each cause
3. Cross-validation prevents overfitting
4. Chi-square test gives objective comparison to known distribution
5. Circular encoding of time prevents artificial discontinuities (23:59 → 00:00)

---

# PART IV: RANK 4 - OVERDISPERSION EXTREMITY (25× Poisson)

## 4.1 Observed Phenomenon

Daily outage counts show:
- Mean: 114.3 events/day
- Variance: 2,847.2 (events/day)²
- Dispersion ratio: 2,847.2 / 114.3 = 24.9

For a Poisson process, dispersion ratio should equal 1.0. This 25× excess indicates extreme temporal clustering.

## 4.2 Research Question

**RQ4:** What is the generative mechanism for 25× overdispersion - is it (a) hidden regimes (normal vs. storm), (b) temporal autocorrelation (cascades), or (c) both?

## 4.3 Hypothesis

**H4:** Daily outage counts follow a two-regime mixture model where:
- Regime 1 ("Normal"): Low-variance Poisson-like process
- Regime 2 ("Storm"): High-variance Negative Binomial process with cascade dynamics

The 25× overdispersion is an artifact of mixing these two regimes.

**Justification:**
The Negative Binomial distribution is the standard model for overdispersed count data. It arises naturally when:
- There is unobserved heterogeneity (hidden "rate" parameter varies)
- There are cascade effects (Gamma-Poisson mixture)

The two-regime hypothesis is supported by the MED analysis: 0.9% of days contribute 68% of CMI. This suggests qualitatively different dynamics on those days.

## 4.4 Mathematical Formulation

### Problem 4.1: Two-Regime Mixture Model for Daily Counts

**Model Specification:**

Let $N(t)$ be the outage count on day t. We model:
$$N(t) \sim \begin{cases} \text{Poisson}(\lambda_1) & \text{with probability } \pi_1 \\ \text{NegBin}(\mu_2, r_2) & \text{with probability } \pi_2 = 1 - \pi_1 \end{cases}$$

**Poisson Distribution:**
$$P(N = k | \text{Regime 1}) = \frac{\lambda_1^k e^{-\lambda_1}}{k!}$$

Mean = Variance = $\lambda_1$

**Negative Binomial Distribution:**
$$P(N = k | \text{Regime 2}) = \binom{k + r_2 - 1}{k} \left(\frac{r_2}{r_2 + \mu_2}\right)^{r_2} \left(\frac{\mu_2}{r_2 + \mu_2}\right)^k$$

Mean = $\mu_2$
Variance = $\mu_2 + \frac{\mu_2^2}{r_2}$ (overdispersed when $r_2 < \infty$)

**Parameters to Estimate:**
- $\pi_1$: Probability of "Normal" regime
- $\lambda_1$: Mean of Normal regime
- $\mu_2$: Mean of Storm regime
- $r_2$: Dispersion parameter of Storm regime (lower = more overdispersed)

**Log-Likelihood:**
$$\mathcal{L}(\pi_1, \lambda_1, \mu_2, r_2) = \sum_{t=1}^{T} \log\left[\pi_1 \cdot P_{Poi}(N(t); \lambda_1) + (1-\pi_1) \cdot P_{NB}(N(t); \mu_2, r_2)\right]$$

## 4.5 Algorithm 5: Regime Detection via EM Algorithm

**Input:**
- Daily outage counts: $\mathbf{N} = [N(1), ..., N(T)]$ where T = 2,557
- Known MEDs: $\mathcal{M} = \{t_1, ..., t_{23}\}$ (for validation only, not used in fitting)

**Output:**
- Parameter estimates: $(\hat{\pi}_1, \hat{\lambda}_1, \hat{\mu}_2, \hat{r}_2)$
- Posterior regime assignment for each day: $P(\text{Regime}_t = 2 | N(t))$
- Marginal overdispersion decomposition

**Algorithm Steps:**

```
Step 1: Initialize Parameters
# Use method of moments for initialization
overall_mean = mean(N)  # ~114.3
overall_var = var(N)   # ~2847

# Assume Normal regime is lower third of days
sorted_N = sort(N)
low_third = sorted_N[0 : T//3]
high_third = sorted_N[2*T//3 : T]

lambda_1_init = mean(low_third)  # ~60
mu_2_init = mean(high_third)     # ~200
r_2_init = mu_2_init^2 / (var(high_third) - mu_2_init)  # Method of moments for NB
pi_1_init = 0.8  # Prior: 80% of days are "normal"

If r_2_init <= 0:
    r_2_init = 1.0  # Fallback if variance is less than mean

Step 2: E-Step (Expectation)
For each day t:
    
    # Likelihood under each regime
    L1[t] = poisson.pmf(N[t], lambda_1)
    L2[t] = nbinom.pmf(N[t], n=r_2, p=r_2/(r_2 + mu_2))
    
    # Posterior probability of regime 2 ("Storm")
    gamma[t] = (1 - pi_1) * L2[t] / (pi_1 * L1[t] + (1 - pi_1) * L2[t])
    
    # Handle numerical issues (log-sum-exp trick if needed)
    If L1[t] == 0 and L2[t] == 0:
        gamma[t] = 0.5  # Uninformative

Step 3: M-Step (Maximization)
# Update mixture proportion
pi_1_new = 1 - mean(gamma)

# Update Poisson parameter (weighted MLE)
lambda_1_new = sum((1 - gamma) * N) / sum(1 - gamma)

# Update Negative Binomial parameters (weighted MLE)
# Mean is straightforward
mu_2_new = sum(gamma * N) / sum(gamma)

# Dispersion r_2 requires numerical optimization
# Profile likelihood: fix r_2, solve for mu_2, then optimize over r_2
def profile_loglik(r):
    p_r = r / (r + mu_2_new)
    return sum(gamma * nbinom.logpmf(N, n=r, p=p_r))

r_2_new = scipy.optimize.minimize_scalar(
    lambda r: -profile_loglik(r),
    bounds=(0.1, 100),
    method='bounded'
).x

Step 4: Iterate Until Convergence
convergence = False
iteration = 0
max_iter = 200
tol = 1e-6

While not convergence and iteration < max_iter:
    # Store old parameters
    params_old = (pi_1, lambda_1, mu_2, r_2)
    
    # E-step
    Compute gamma[1:T] as above
    
    # M-step
    pi_1, lambda_1, mu_2, r_2 = update_parameters()
    
    # Check convergence
    params_new = (pi_1, lambda_1, mu_2, r_2)
    param_change = max(|params_new - params_old|)
    
    If param_change < tol:
        convergence = True
    
    iteration += 1

Step 5: Compute Marginal Overdispersion Decomposition
# The observed overdispersion comes from two sources:
# 1. Within-regime variance
# 2. Between-regime variance (mixing)

# Within-regime variance
Var_within = pi_1 * lambda_1 + (1 - pi_1) * (mu_2 + mu_2^2 / r_2)

# Between-regime variance
E_N_sq = pi_1 * (lambda_1 + lambda_1^2) + (1 - pi_1) * (mu_2 + mu_2^2 + mu_2^2/r_2 + mu_2)
E_N = pi_1 * lambda_1 + (1 - pi_1) * mu_2
Var_between = E_N_sq - E_N^2 - Var_within

Total_variance = Var_within + Var_between
Observed_variance = var(N)

Report:
    "Within-regime variance: {Var_within:.1f} ({100*Var_within/Total_variance:.1f}%)"
    "Between-regime variance: {Var_between:.1f} ({100*Var_between/Total_variance:.1f}%)"
    "Theoretical total: {Total_variance:.1f}"
    "Observed variance: {Observed_variance:.1f}"

Step 6: Validate Against Known MEDs
# Classify each day based on posterior probability
predicted_storm = (gamma > 0.5)

# Compare to known MEDs
MED_indicator = [1 if t in known_MEDs else 0 for t in 1:T]

# Confusion matrix
TP = sum(predicted_storm & MED_indicator)  # Correctly identified MEDs
FP = sum(predicted_storm & ~MED_indicator) # False alarms
FN = sum(~predicted_storm & MED_indicator) # Missed MEDs
TN = sum(~predicted_storm & ~MED_indicator)

Sensitivity = TP / (TP + FN)  # Should be high (>0.8) for good model
Specificity = TN / (TN + FP)  # Should be high (>0.9) given rarity of MEDs

AUC = compute_AUC(gamma, MED_indicator)

Report:
    "Sensitivity (MED detection): {Sensitivity:.2%}"
    "Specificity: {Specificity:.2%}"
    "AUC: {AUC:.3f}"

Step 7: Residual Diagnostics
# If model is correct, the "de-mixed" data should have appropriate variance

For days classified as Regime 1:
    residuals_1 = (N[regime==1] - lambda_1) / sqrt(lambda_1)
    # Should be approximately N(0, 1) for large lambda_1

For days classified as Regime 2:
    residuals_2 = (N[regime==2] - mu_2) / sqrt(mu_2 + mu_2^2/r_2)
    # Should be approximately N(0, 1)

Normality test (Shapiro-Wilk) on each set of residuals
QQ-plots for visual inspection

Output:
    - Parameter estimates with standard errors (from Hessian)
    - Regime assignments for each day
    - Overdispersion decomposition
    - Validation metrics against known MEDs
    - Residual diagnostics
```

**Expected Results:**
- $\hat{\pi}_1$ ≈ 0.85-0.95 (85-95% of days are "Normal")
- $\hat{\lambda}_1$ ≈ 70-100 (baseline failure rate)
- $\hat{\mu}_2$ ≈ 300-600 (storm day failure rate)
- $\hat{r}_2$ ≈ 1-5 (high overdispersion within storm regime)
- Sensitivity for MED detection > 80%
- Between-regime variance explains majority of overdispersion

**Why This Algorithm is Rigorous:**
1. EM algorithm is the standard method for mixture model estimation with proven convergence properties
2. Method of moments initialization provides good starting point
3. Profile likelihood for r₂ avoids unstable joint optimization
4. Validation against known MEDs provides external check
5. Residual diagnostics test model assumptions
6. Overdispersion decomposition gives interpretable explanation

---

# PART V: CONTINUED IN SEPARATE SECTIONS

Due to document length, the remaining ranks (5-10) each containing:
- Full mathematical formulations
- Step-by-step algorithms with inputs/outputs
- Justification for method choices
- Validation procedures
- Expected results

Will be provided in continuation sections. Each rank follows the same rigorous structure demonstrated above for Ranks 1-4.

---

# SUMMARY: METHODOLOGICAL JUSTIFICATION FRAMEWORK

For each algorithm in this document, we have provided:

1. **Phenomenon Description**: Exact statistics from the technical report
2. **Research Question**: Specific, falsifiable inquiry
3. **Hypothesis**: Testable statement with mechanistic justification
4. **Mathematical Formulation**: 
   - Notation definitions
   - Probability models
   - Likelihood functions
   - Objective functions
5. **Algorithm Specification**:
   - Precise inputs with data types and dimensions
   - Precise outputs with interpretations
   - Step-by-step pseudocode
   - Numerical considerations (initialization, convergence, edge cases)
6. **Validation Procedure**:
   - Cross-validation strategy
   - External validation against known ground truth
   - Residual diagnostics
7. **Expected Results**: Quantitative predictions if hypothesis is true
8. **Falsifiability**: What results would reject the hypothesis

This framework ensures that every proposed method is:
- **Grounded**: Connected to observed data patterns
- **Justified**: Uses appropriate statistical models for the data type
- **Reproducible**: Fully specified with no hidden choices
- **Testable**: Has clear success/failure criteria

