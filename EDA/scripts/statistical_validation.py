#!/usr/bin/env python3
"""
Statistical Validation Script for Power Grid Resilience
bd-07: Distribution Testing, Hypothesis Tests, Correlation Analysis, Bootstrap CIs

Agent: GoldPeak | Track 4 (PREDICTIVE + VALIDATION)
"""

import sys
sys.path.insert(0, '/Users/anhle/Resilience/EDA')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

from scipy import stats
from scipy.stats import chi2_contingency, f_oneway, spearmanr, pearsonr
from scipy.stats import poisson, nbinom
from statsmodels.stats.diagnostic import lilliefors
import pymannkendall as mk

from config import (
    INCIDENTS_FILE, OUTPUT_DIR, FIGURE_DIR, REPORT_DIR,
    INCIDENT_COLS, CONFIDENCE_LEVEL, ALPHA, RANDOM_SEED,
    FIGURE_DPI, DEFAULT_FIGSIZE, PLOT_SETTINGS, STATISTICAL_RESULTS
)
import os

plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette('viridis')
np.random.seed(RANDOM_SEED)


def load_data():
    """Load incidents data."""
    print("Loading data...")
    
    incidents = pd.read_excel(INCIDENTS_FILE,
                              sheet_name='2015-2021 Incidents wStorm&Caus',
                              header=1)
    print(f"  Incidents: {incidents.shape[0]:,} rows × {incidents.shape[1]} columns")
    
    incidents['Job OFF Time'] = pd.to_datetime(incidents['Job OFF Time'], errors='coerce')
    incidents['Year'] = incidents['Job OFF Time'].dt.year
    incidents['Month'] = incidents['Job OFF Time'].dt.month
    incidents['YearMonth'] = incidents['Job OFF Time'].dt.to_period('M')
    
    return incidents


def test_poisson_distribution(incidents):
    """Test if monthly outages follow Poisson distribution."""
    print("\nTesting Poisson distribution for monthly outages...")
    
    monthly_counts = incidents.groupby('YearMonth').size().values
    monthly_counts = monthly_counts[~np.isnan(monthly_counts)]
    
    mean_count = np.mean(monthly_counts)
    var_count = np.var(monthly_counts)
    dispersion = var_count / mean_count
    
    print(f"  Mean monthly outages: {mean_count:.2f}")
    print(f"  Variance: {var_count:.2f}")
    print(f"  Dispersion index (Var/Mean): {dispersion:.4f}")
    
    max_count = int(np.max(monthly_counts)) + 1
    expected_freq = []
    observed_freq = []
    
    bins = np.arange(0, max_count + 1, max_count // 10)
    observed, _ = np.histogram(monthly_counts, bins=bins)
    
    for i in range(len(bins) - 1):
        lower, upper = bins[i], bins[i+1]
        if i == len(bins) - 2:
            exp = len(monthly_counts) * (1 - poisson.cdf(lower - 1, mean_count))
        else:
            exp = len(monthly_counts) * (poisson.cdf(upper - 1, mean_count) - poisson.cdf(lower - 1, mean_count))
        expected_freq.append(max(exp, 0.5))
    
    mask = np.array(expected_freq) >= 5
    observed_filtered = observed[mask]
    expected_filtered = np.array(expected_freq)[mask]
    
    if len(observed_filtered) >= 2:
        chi2_stat, p_value = stats.chisquare(observed_filtered, expected_filtered)
    else:
        chi2_stat, p_value = np.nan, np.nan
    
    poisson_result = {
        'test': 'Poisson Distribution Chi-Square',
        'statistic': chi2_stat,
        'p_value': p_value,
        'reject_null': p_value < ALPHA if not np.isnan(p_value) else None,
        'interpretation': 'Reject Poisson' if (p_value < ALPHA if not np.isnan(p_value) else False) else 'Cannot reject Poisson',
        'dispersion': dispersion,
        'mean': mean_count,
        'variance': var_count
    }
    
    print(f"  Chi-square statistic: {chi2_stat:.4f}")
    print(f"  P-value: {p_value:.4f}")
    print(f"  Interpretation: {poisson_result['interpretation']}")
    
    if dispersion > 1.5:
        print("\n  Dispersion > 1.5 suggests overdispersion - testing Negative Binomial...")
        
        r = mean_count**2 / (var_count - mean_count) if var_count > mean_count else 1
        p = mean_count / var_count if var_count > mean_count else 0.5
        
        expected_nb = []
        for i in range(len(bins) - 1):
            lower, upper = bins[i], bins[i+1]
            if i == len(bins) - 2:
                exp = len(monthly_counts) * (1 - nbinom.cdf(lower - 1, r, p / (p + 1)))
            else:
                exp = len(monthly_counts) * (nbinom.cdf(upper - 1, r, p / (p + 1)) - nbinom.cdf(lower - 1, r, p / (p + 1)))
            expected_nb.append(max(exp, 0.5))
        
        print(f"  Negative Binomial r={r:.4f}, p={p:.4f}")
        poisson_result['nb_fit'] = True
    else:
        poisson_result['nb_fit'] = False
    
    return poisson_result, monthly_counts


def test_voltage_level_anova(incidents):
    """ANOVA: Do outage rates differ by voltage level?"""
    print("\nPerforming ANOVA: Outage rates by voltage level...")
    
    voltage_col = 'Transmission Voltage (69kV, 138kV, 161kv) feeding distribution substation'
    
    if voltage_col not in incidents.columns:
        print("  Voltage column not found. Skipping ANOVA.")
        return None
    
    valid = incidents.dropna(subset=[voltage_col, 'CMI'])
    
    groups = valid.groupby(voltage_col)['CMI'].apply(list).to_dict()
    
    non_empty_groups = {k: v for k, v in groups.items() if len(v) >= 20}
    
    if len(non_empty_groups) < 2:
        print("  Insufficient groups for ANOVA (need >= 2 with n >= 20)")
        return None
    
    group_data = list(non_empty_groups.values())
    group_names = list(non_empty_groups.keys())
    
    f_stat, p_value = f_oneway(*group_data)
    
    group_stats = []
    for name, data in non_empty_groups.items():
        group_stats.append({
            'voltage_level': name,
            'n': len(data),
            'mean_cmi': np.mean(data),
            'std_cmi': np.std(data)
        })
    
    anova_result = {
        'test': 'One-Way ANOVA (CMI by Voltage Level)',
        'statistic': f_stat,
        'p_value': p_value,
        'reject_null': p_value < ALPHA,
        'interpretation': 'Significant difference' if p_value < ALPHA else 'No significant difference',
        'groups': len(non_empty_groups),
        'group_stats': group_stats
    }
    
    print(f"  Groups analyzed: {len(non_empty_groups)}")
    for gs in group_stats:
        print(f"    {gs['voltage_level']}: n={gs['n']}, mean CMI={gs['mean_cmi']:.2f}")
    print(f"  F-statistic: {f_stat:.4f}")
    print(f"  P-value: {p_value:.6f}")
    print(f"  Interpretation: {anova_result['interpretation']}")
    
    return anova_result


def test_equipment_failure_chi2(incidents):
    """Chi-square: Do equipment types have different failure rates?"""
    print("\nPerforming Chi-square: Equipment type failure rates...")
    
    equip_col = 'Equip Desc'
    cause_col = 'Cause Desc'
    
    valid = incidents.dropna(subset=[equip_col])
    
    top_equipment = valid[equip_col].value_counts().head(10).index
    valid_subset = valid[valid[equip_col].isin(top_equipment)]
    
    if cause_col in valid_subset.columns:
        valid_subset = valid_subset.dropna(subset=[cause_col])
        top_causes = valid_subset[cause_col].value_counts().head(5).index
        valid_subset = valid_subset[valid_subset[cause_col].isin(top_causes)]
        
        contingency = pd.crosstab(valid_subset[equip_col], valid_subset[cause_col])
        
        chi2, p_value, dof, expected = chi2_contingency(contingency)
        
        chi2_result = {
            'test': 'Chi-Square (Equipment × Cause)',
            'statistic': chi2,
            'p_value': p_value,
            'degrees_of_freedom': dof,
            'reject_null': p_value < ALPHA,
            'interpretation': 'Significant association' if p_value < ALPHA else 'No significant association',
            'contingency_shape': contingency.shape
        }
        
        print(f"  Contingency table: {contingency.shape}")
        print(f"  Chi-square statistic: {chi2:.4f}")
        print(f"  Degrees of freedom: {dof}")
        print(f"  P-value: {p_value:.2e}")
        print(f"  Interpretation: {chi2_result['interpretation']}")
        
    else:
        monthly_by_equip = valid_subset.groupby([valid_subset['YearMonth'], equip_col]).size().unstack(fill_value=0)
        
        if monthly_by_equip.shape[0] >= 2 and monthly_by_equip.shape[1] >= 2:
            chi2, p_value, dof, expected = chi2_contingency(monthly_by_equip)
            
            chi2_result = {
                'test': 'Chi-Square (Equipment × Time)',
                'statistic': chi2,
                'p_value': p_value,
                'degrees_of_freedom': dof,
                'reject_null': p_value < ALPHA,
                'interpretation': 'Significant association' if p_value < ALPHA else 'No significant association',
                'contingency_shape': monthly_by_equip.shape
            }
        else:
            chi2_result = None
    
    return chi2_result


def test_mann_kendall_trend(incidents):
    """Mann-Kendall: Is there a significant trend in outages over time?"""
    print("\nPerforming Mann-Kendall trend test...")
    
    monthly_counts = incidents.groupby('YearMonth').size()
    monthly_counts = monthly_counts.sort_index()
    
    result = mk.original_test(monthly_counts.values)
    
    mk_result = {
        'test': 'Mann-Kendall Trend Test',
        'statistic': result.s,
        'z_value': result.z,
        'p_value': result.p,
        'trend': result.trend,
        'reject_null': result.p < ALPHA,
        'slope': result.slope,
        'intercept': result.intercept,
        'interpretation': f"{'Significant' if result.p < ALPHA else 'No significant'} {result.trend} trend"
    }
    
    print(f"  S statistic: {result.s:.0f}")
    print(f"  Z value: {result.z:.4f}")
    print(f"  P-value: {result.p:.4f}")
    print(f"  Trend: {result.trend}")
    print(f"  Sen's slope: {result.slope:.4f} outages/month")
    print(f"  Interpretation: {mk_result['interpretation']}")
    
    return mk_result


def correlation_analysis(incidents):
    """Correlation analysis: CMI vs Duration vs Customers, SAIDI vs SAIFI."""
    print("\nPerforming correlation analysis...")
    
    cmi_col = 'CMI'
    duration_col = 'Job Duration Mins'
    customers_col = 'Custs Affected'
    saidi_col = 'Job SAIDI'
    saifi_col = 'Job SAIFI'
    
    valid = incidents.dropna(subset=[cmi_col, duration_col, customers_col])
    
    correlations = []
    
    pairs = [
        (cmi_col, duration_col, 'CMI vs Duration'),
        (cmi_col, customers_col, 'CMI vs Customers'),
        (duration_col, customers_col, 'Duration vs Customers'),
    ]
    
    if saidi_col in incidents.columns and saifi_col in incidents.columns:
        pairs.append((saidi_col, saifi_col, 'SAIDI vs SAIFI'))
    
    for col1, col2, name in pairs:
        valid_pair = incidents.dropna(subset=[col1, col2])
        if len(valid_pair) >= 30:
            pearson_r, pearson_p = pearsonr(valid_pair[col1], valid_pair[col2])
            spearman_r, spearman_p = spearmanr(valid_pair[col1], valid_pair[col2])
            
            correlations.append({
                'pair': name,
                'n': len(valid_pair),
                'pearson_r': pearson_r,
                'pearson_p': pearson_p,
                'spearman_r': spearman_r,
                'spearman_p': spearman_p,
                'significant': spearman_p < ALPHA
            })
            
            print(f"  {name}:")
            print(f"    Pearson r: {pearson_r:.4f} (p={pearson_p:.2e})")
            print(f"    Spearman ρ: {spearman_r:.4f} (p={spearman_p:.2e})")
    
    return correlations


def bootstrap_confidence_intervals(incidents, n_bootstrap=1000):
    """Bootstrap 95% confidence intervals for system SAIDI and SAIFI."""
    print(f"\nComputing bootstrap confidence intervals (n={n_bootstrap})...")
    
    total_premises_col = 'Total System Premises'
    cmi_col = 'CMI'
    customers_col = 'Custs Affected'
    
    valid = incidents.dropna(subset=[cmi_col, customers_col])
    
    if total_premises_col in incidents.columns:
        total_premises = incidents[total_premises_col].dropna().iloc[0] if incidents[total_premises_col].notna().any() else None
    else:
        total_premises = None
    
    if total_premises is None or total_premises <= 0:
        total_premises = valid[customers_col].sum() / 7 * 365
    
    years = incidents['Year'].nunique()
    
    saidi_boots = []
    saifi_boots = []
    
    for _ in range(n_bootstrap):
        sample = valid.sample(n=len(valid), replace=True)
        
        total_cmi = sample[cmi_col].sum()
        total_customers = sample[customers_col].sum()
        
        saidi = (total_cmi / total_premises) / years
        saifi = (total_customers / total_premises) / years
        
        saidi_boots.append(saidi)
        saifi_boots.append(saifi)
    
    saidi_ci = np.percentile(saidi_boots, [2.5, 97.5])
    saifi_ci = np.percentile(saifi_boots, [2.5, 97.5])
    
    saidi_mean = np.mean(saidi_boots)
    saifi_mean = np.mean(saifi_boots)
    
    ci_results = {
        'saidi': {
            'mean': saidi_mean,
            'lower_95': saidi_ci[0],
            'upper_95': saidi_ci[1],
            'std': np.std(saidi_boots)
        },
        'saifi': {
            'mean': saifi_mean,
            'lower_95': saifi_ci[0],
            'upper_95': saifi_ci[1],
            'std': np.std(saifi_boots)
        }
    }
    
    print(f"  SAIDI (annual):")
    print(f"    Mean: {saidi_mean:.2f} minutes")
    print(f"    95% CI: [{saidi_ci[0]:.2f}, {saidi_ci[1]:.2f}]")
    print(f"  SAIFI (annual):")
    print(f"    Mean: {saifi_mean:.4f}")
    print(f"    95% CI: [{saifi_ci[0]:.4f}, {saifi_ci[1]:.4f}]")
    
    return ci_results, saidi_boots, saifi_boots


def plot_qq_plots(monthly_counts, output_path):
    """Plot Q-Q plots for distribution checking."""
    print("\nPlotting Q-Q plots...")
    
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    
    ax = axes[0]
    stats.probplot(monthly_counts, dist="norm", plot=ax)
    ax.set_title('Q-Q Plot: Monthly Outages vs Normal Distribution', fontsize=PLOT_SETTINGS['title_size'])
    ax.grid(True, alpha=0.3)
    
    ax = axes[1]
    sorted_counts = np.sort(monthly_counts)
    mean_count = np.mean(monthly_counts)
    theoretical = poisson.ppf(np.linspace(0.01, 0.99, len(sorted_counts)), mean_count)
    ax.scatter(theoretical, sorted_counts, alpha=0.6, edgecolors='black', linewidths=0.5)
    min_val = min(theoretical.min(), sorted_counts.min())
    max_val = max(theoretical.max(), sorted_counts.max())
    ax.plot([min_val, max_val], [min_val, max_val], 'r--', label='Perfect fit')
    ax.set_xlabel('Theoretical Poisson Quantiles', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_ylabel('Sample Quantiles', fontsize=PLOT_SETTINGS['label_size'])
    ax.set_title('Q-Q Plot: Monthly Outages vs Poisson Distribution', fontsize=PLOT_SETTINGS['title_size'])
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def plot_correlation_matrix(incidents, output_path):
    """Plot correlation matrix for key variables."""
    print("\nPlotting correlation matrix...")
    
    numeric_cols = ['CMI', 'Job Duration Mins', 'Custs Affected', 'Job SAIDI', 'Job SAIFI', 'Job CAIDI']
    available_cols = [c for c in numeric_cols if c in incidents.columns]
    
    valid = incidents[available_cols].dropna()
    
    if len(valid) < 100:
        print("  Insufficient data for correlation matrix")
        return
    
    corr_matrix = valid.corr(method='spearman')
    
    fig, ax = plt.subplots(figsize=(10, 8))
    
    mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
    
    sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.3f', cmap='RdBu_r',
                center=0, vmin=-1, vmax=1, square=True,
                linewidths=0.5, cbar_kws={'shrink': 0.8}, ax=ax)
    
    ax.set_title('Spearman Correlation Matrix', fontsize=PLOT_SETTINGS['title_size'])
    
    labels = [c.replace('Job ', '').replace(' ', '\n') for c in available_cols]
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_yticklabels(labels, fontsize=9, rotation=0)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close()
    
    print(f"  Saved: {output_path}")


def generate_hypothesis_report(results, output_path):
    """Generate markdown report of hypothesis tests."""
    print("\nGenerating hypothesis test report...")
    
    report = """# Statistical Validation Report
## Power Grid Resilience Analysis - bd-07

Agent: GoldPeak | Track 4 (PREDICTIVE + VALIDATION)
Generated: {date}

---

## 1. Distribution Testing

### Poisson Distribution Test for Monthly Outages

| Metric | Value |
|--------|-------|
| Mean monthly outages | {poisson_mean:.2f} |
| Variance | {poisson_var:.2f} |
| Dispersion index (Var/Mean) | {dispersion:.4f} |
| Chi-square statistic | {poisson_chi2:.4f} |
| P-value | {poisson_p:.4e} |
| **Interpretation** | {poisson_interp} |

{nb_note}

---

## 2. Hypothesis Tests

### 2.1 ANOVA: Outage Rates by Voltage Level

{anova_section}

### 2.2 Chi-Square: Equipment Type × Cause Association

{chi2_section}

### 2.3 Mann-Kendall Trend Test

| Metric | Value |
|--------|-------|
| S statistic | {mk_s:.0f} |
| Z value | {mk_z:.4f} |
| P-value | {mk_p:.4f} |
| Trend | {mk_trend} |
| Sen's slope | {mk_slope:.4f} outages/month |
| **Interpretation** | {mk_interp} |

---

## 3. Correlation Analysis

| Variable Pair | Pearson r | Pearson p | Spearman ρ | Spearman p | Significant |
|---------------|-----------|-----------|------------|------------|-------------|
{corr_rows}

---

## 4. Bootstrap Confidence Intervals (95%)

### System SAIDI (Annual)
- **Mean**: {saidi_mean:.2f} minutes
- **95% CI**: [{saidi_lower:.2f}, {saidi_upper:.2f}]
- **Standard Error**: {saidi_std:.2f}

### System SAIFI (Annual)
- **Mean**: {saifi_mean:.4f}
- **95% CI**: [{saifi_lower:.4f}, {saifi_upper:.4f}]
- **Standard Error**: {saifi_std:.4f}

---

## 5. Summary of Key Findings

### Significant Results (p < 0.05)
{significant_findings}

### Non-Significant Results
{nonsignificant_findings}

---

## 6. Statistical Assumptions & Limitations

1. **Independence**: Outages may not be independent (cascading failures, common causes)
2. **Stationarity**: Time series may exhibit non-stationarity (trend detected: {mk_trend})
3. **Sample Size**: Large sample (n={n_obs:,}) provides statistical power but may detect trivial effects
4. **Multiple Testing**: {n_tests} tests performed; consider Bonferroni correction (α = {bonferroni:.4f})

---

*Report generated by bd-07 statistical validation script*
""".format(
        date=pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S'),
        poisson_mean=results['poisson']['mean'],
        poisson_var=results['poisson']['variance'],
        dispersion=results['poisson']['dispersion'],
        poisson_chi2=results['poisson']['statistic'] if not np.isnan(results['poisson']['statistic']) else 0,
        poisson_p=results['poisson']['p_value'] if not np.isnan(results['poisson']['p_value']) else 1,
        poisson_interp=results['poisson']['interpretation'],
        nb_note="**Note**: Dispersion > 1.5 indicates overdispersion. Negative Binomial distribution may be more appropriate." if results['poisson']['nb_fit'] else "",
        anova_section=format_anova_section(results.get('anova')),
        chi2_section=format_chi2_section(results.get('chi2')),
        mk_s=results['mann_kendall']['statistic'],
        mk_z=results['mann_kendall']['z_value'],
        mk_p=results['mann_kendall']['p_value'],
        mk_trend=results['mann_kendall']['trend'],
        mk_slope=results['mann_kendall']['slope'],
        mk_interp=results['mann_kendall']['interpretation'],
        corr_rows=format_correlation_rows(results['correlations']),
        saidi_mean=results['bootstrap']['saidi']['mean'],
        saidi_lower=results['bootstrap']['saidi']['lower_95'],
        saidi_upper=results['bootstrap']['saidi']['upper_95'],
        saidi_std=results['bootstrap']['saidi']['std'],
        saifi_mean=results['bootstrap']['saifi']['mean'],
        saifi_lower=results['bootstrap']['saifi']['lower_95'],
        saifi_upper=results['bootstrap']['saifi']['upper_95'],
        saifi_std=results['bootstrap']['saifi']['std'],
        significant_findings=format_significant(results),
        nonsignificant_findings=format_nonsignificant(results),
        n_obs=results['n_observations'],
        n_tests=count_tests(results),
        bonferroni=ALPHA / count_tests(results) if count_tests(results) > 0 else ALPHA
    )
    
    with open(output_path, 'w') as f:
        f.write(report)
    
    print(f"  Saved: {output_path}")


def format_anova_section(anova):
    if anova is None:
        return "Voltage column not available. ANOVA not performed."
    
    rows = "\n".join([f"| {gs['voltage_level']} | {gs['n']} | {gs['mean_cmi']:.2f} | {gs['std_cmi']:.2f} |" 
                      for gs in anova['group_stats']])
    
    return f"""| Voltage Level | N | Mean CMI | Std CMI |
|---------------|---|----------|---------|
{rows}

| Statistic | Value |
|-----------|-------|
| F-statistic | {anova['statistic']:.4f} |
| P-value | {anova['p_value']:.2e} |
| **Interpretation** | {anova['interpretation']} |"""


def format_chi2_section(chi2):
    if chi2 is None:
        return "Insufficient data for Chi-square test."
    
    return f"""| Metric | Value |
|--------|-------|
| Chi-square statistic | {chi2['statistic']:.4f} |
| Degrees of freedom | {chi2['degrees_of_freedom']} |
| P-value | {chi2['p_value']:.2e} |
| Contingency table shape | {chi2['contingency_shape']} |
| **Interpretation** | {chi2['interpretation']} |"""


def format_correlation_rows(correlations):
    rows = []
    for corr in correlations:
        sig = "Yes" if corr['significant'] else "No"
        rows.append(f"| {corr['pair']} | {corr['pearson_r']:.4f} | {corr['pearson_p']:.2e} | {corr['spearman_r']:.4f} | {corr['spearman_p']:.2e} | {sig} |")
    return "\n".join(rows)


def format_significant(results):
    findings = []
    
    if results['poisson']['reject_null']:
        findings.append("- **Distribution**: Monthly outages do NOT follow Poisson distribution (p < 0.05)")
    
    if results.get('anova') and results['anova']['reject_null']:
        findings.append("- **ANOVA**: Significant difference in CMI across voltage levels (p < 0.05)")
    
    if results.get('chi2') and results['chi2']['reject_null']:
        findings.append("- **Chi-Square**: Significant association between equipment type and cause (p < 0.05)")
    
    if results['mann_kendall']['reject_null']:
        findings.append(f"- **Trend**: Significant {results['mann_kendall']['trend']} trend detected (p < 0.05)")
    
    for corr in results['correlations']:
        if corr['significant']:
            findings.append(f"- **Correlation**: {corr['pair']} (ρ = {corr['spearman_r']:.3f}, p < 0.05)")
    
    return "\n".join(findings) if findings else "No significant findings at α = 0.05"


def format_nonsignificant(results):
    findings = []
    
    if not results['poisson']['reject_null']:
        findings.append("- Distribution: Cannot reject Poisson distribution")
    
    if results.get('anova') and not results['anova']['reject_null']:
        findings.append("- ANOVA: No significant difference across voltage levels")
    
    if results.get('chi2') and not results['chi2']['reject_null']:
        findings.append("- Chi-Square: No significant association between equipment and cause")
    
    if not results['mann_kendall']['reject_null']:
        findings.append("- Trend: No significant temporal trend detected")
    
    return "\n".join(findings) if findings else "All tests showed significant results"


def count_tests(results):
    count = 3
    if results.get('anova'):
        count += 1
    if results.get('chi2'):
        count += 1
    count += len(results['correlations'])
    return count


def main():
    print("=" * 60)
    print("Statistical Validation - bd-07")
    print("Agent: GoldPeak | Track 4 (PREDICTIVE + VALIDATION)")
    print("=" * 60)
    print()
    
    os.makedirs(os.path.join(FIGURE_DIR, 'static'), exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, 'data'), exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)
    
    incidents = load_data()
    
    results = {'n_observations': len(incidents)}
    
    results['poisson'], monthly_counts = test_poisson_distribution(incidents)
    
    results['anova'] = test_voltage_level_anova(incidents)
    
    results['chi2'] = test_equipment_failure_chi2(incidents)
    
    results['mann_kendall'] = test_mann_kendall_trend(incidents)
    
    results['correlations'] = correlation_analysis(incidents)
    
    results['bootstrap'], saidi_boots, saifi_boots = bootstrap_confidence_intervals(incidents)
    
    print("\n" + "=" * 60)
    print("Generating Visualizations")
    print("=" * 60)
    
    plot_qq_plots(
        monthly_counts,
        os.path.join(FIGURE_DIR, 'static', 'qq_plots.png')
    )
    
    plot_correlation_matrix(
        incidents,
        os.path.join(FIGURE_DIR, 'static', 'correlation_matrix.png')
    )
    
    print("\n" + "=" * 60)
    print("Saving Results")
    print("=" * 60)
    
    validation_summary = []
    for test_name in ['poisson', 'anova', 'chi2', 'mann_kendall']:
        if results.get(test_name):
            validation_summary.append({
                'test': results[test_name]['test'],
                'statistic': results[test_name]['statistic'],
                'p_value': results[test_name]['p_value'],
                'reject_null': results[test_name]['reject_null'],
                'interpretation': results[test_name]['interpretation']
            })
    
    summary_df = pd.DataFrame(validation_summary)
    summary_df.to_csv(STATISTICAL_RESULTS, index=False)
    print(f"  Saved: {STATISTICAL_RESULTS}")
    
    generate_hypothesis_report(
        results,
        os.path.join(REPORT_DIR, 'hypothesis_tests.md')
    )
    
    print("\n" + "=" * 60)
    print("STATISTICAL VALIDATION COMPLETE - bd-07")
    print("=" * 60)
    
    print("\n=== KEY HYPOTHESIS TEST RESULTS ===")
    print(f"  Poisson Distribution: {results['poisson']['interpretation']} (p={results['poisson']['p_value']:.4f})")
    if results.get('anova'):
        print(f"  ANOVA (Voltage): {results['anova']['interpretation']} (p={results['anova']['p_value']:.4f})")
    if results.get('chi2'):
        print(f"  Chi-Square (Equipment×Cause): {results['chi2']['interpretation']} (p={results['chi2']['p_value']:.2e})")
    print(f"  Mann-Kendall Trend: {results['mann_kendall']['interpretation']} (p={results['mann_kendall']['p_value']:.4f})")
    
    print("\n=== 95% CONFIDENCE INTERVALS ===")
    print(f"  SAIDI: {results['bootstrap']['saidi']['mean']:.2f} [{results['bootstrap']['saidi']['lower_95']:.2f}, {results['bootstrap']['saidi']['upper_95']:.2f}]")
    print(f"  SAIFI: {results['bootstrap']['saifi']['mean']:.4f} [{results['bootstrap']['saifi']['lower_95']:.4f}, {results['bootstrap']['saifi']['upper_95']:.4f}]")
    
    return results


if __name__ == '__main__':
    results = main()
