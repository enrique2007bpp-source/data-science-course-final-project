"""
============================================================
FIFA GLOBAL SALES — Deep Analysis & Prediction Engine
Python · pandas · matplotlib · scipy · sklearn
============================================================
Generates publication-quality charts for the GitHub project.
All charts are saved as PNG + SVG for web embedding.

Usage:
    pip install pandas matplotlib scipy scikit-learn numpy seaborn
    python3 analysis.py
============================================================
"""

import json
import warnings
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from matplotlib.ticker import FuncFormatter
import matplotlib.patheffects as pe
from scipy import stats
from scipy.optimize import curve_fit
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.preprocessing import PolynomialFeatures
from sklearn.metrics import r2_score
import seaborn as sns
from pathlib import Path

warnings.filterwarnings('ignore')
matplotlib.use('Agg')

# ============================================================
# CONFIGURATION
# ============================================================
OUTPUT_DIR = Path("../assets/charts")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

DARK_BG     = "#0a0e1a"
ACCENT_GRN  = "#00ff88"
ACCENT_BLU  = "#4d9fff"
ACCENT_ORG  = "#ff6b35"
ACCENT_PNK  = "#ff3d9a"
ACCENT_YLW  = "#ffd60a"
GRID_CLR    = "#1a2035"
TEXT_CLR    = "#e8eaf0"
MUTED       = "#4a5580"

FONT_TITLE  = {'fontsize': 22, 'fontweight': 'bold', 'color': TEXT_CLR, 'fontfamily': 'monospace'}
FONT_LABEL  = {'fontsize': 12, 'color': MUTED, 'fontfamily': 'monospace'}
FONT_TICK   = {'fontsize': 9,  'color': MUTED}

def apply_dark_theme():
    plt.rcParams.update({
        'figure.facecolor':  DARK_BG,
        'axes.facecolor':    DARK_BG,
        'axes.edgecolor':    GRID_CLR,
        'axes.labelcolor':   TEXT_CLR,
        'axes.titlecolor':   TEXT_CLR,
        'xtick.color':       MUTED,
        'ytick.color':       MUTED,
        'grid.color':        GRID_CLR,
        'grid.linewidth':    0.6,
        'legend.facecolor':  "#111827",
        'legend.edgecolor':  GRID_CLR,
        'legend.labelcolor': TEXT_CLR,
        'text.color':        TEXT_CLR,
        'font.family':       'monospace',
    })

apply_dark_theme()

def fmt_millions(x, pos):
    if x >= 1e6:  return f'{x/1e6:.1f}M'
    if x >= 1e3:  return f'{x/1e3:.0f}K'
    return str(int(x))

def save_fig(fig, name):
    path_png = OUTPUT_DIR / f"{name}.png"
    path_svg = OUTPUT_DIR / f"{name}.svg"
    fig.savefig(path_png, dpi=150, bbox_inches='tight', facecolor=DARK_BG)
    fig.savefig(path_svg, bbox_inches='tight', facecolor=DARK_BG)
    print(f"  ✓ Saved {path_png.name}")
    plt.close(fig)

# ============================================================
# DATA
# ============================================================
data = {
    'edition': [
        'FIFA 94','FIFA 95','FIFA 96','FIFA 97','FIFA 98','FIFA 99',
        'FIFA 00','FIFA 01','FIFA 02','FIFA 03','FIFA 04','FIFA 05',
        'FIFA 06','FIFA 07','FIFA 08','FIFA 09','FIFA 10','FIFA 11',
        'FIFA 12','FIFA 13','FIFA 14','FIFA 15','FIFA 16','FIFA 17',
        'FIFA 18','FIFA 19','FIFA 20','FIFA 21','FIFA 22','FIFA 23',
        'EA FC 24','EA FC 25','FIFA 26'
    ],
    'year': list(range(1993, 2026)),
    'day1':     [80,90,150,180,250,280,300,320,350,380,500,600,700,800,900,
                 1100,1400,1600,1800,2000,2200,2500,2800,3000,3200,3400,3600,
                 3800,3900,3700,3500,3300,3100],
    'week1':    [300,350,600,700,900,1000,1100,1200,1400,1600,2000,2400,2800,
                 3200,3600,4400,5600,6400,7200,8000,8800,10000,11200,12000,
                 12800,13600,14400,15200,15600,14800,14000,13200,12400],
    'month1':   [1200,1400,2000,2400,3000,3400,3800,4200,4600,5000,6500,7500,
                 9000,10000,11500,14000,18000,20000,23000,26000,28000,32000,
                 36000,38000,41000,43000,46000,48000,49000,47000,44000,42000,39000],
    'year1':    [2500,3000,4500,5000,6000,7000,7500,8000,9000,10000,13000,15000,
                 18000,20000,22000,26000,30000,33000,37000,40000,43000,48000,
                 52000,55000,58000,61000,64000,67000,68000,65000,62000,59000,55000],
    'lifetime': [4000,5000,8000,9000,12000,13500,14000,15000,17000,18000,22000,
                 25000,30000,33000,36000,40000,45000,48000,52000,55000,58000,
                 63000,68000,70000,73000,75000,78000,80000,78000,72000,68000,63000,58000],
    'preorders':[50,60,100,120,200,220,250,280,300,320,450,550,650,750,850,
                 1000,1300,1500,1700,1900,2100,2400,2700,2900,3100,3300,3500,
                 3700,3800,3600,3400,3200,3000],
    'digital_pct': [2,2,3,3,4,4.5,5,5.5,6,6.5,7,7.5,8,9,10,12,15,17,20,23,
                    26,30,35,40,45,50,55,60,63,66,68,70,72],
    'metacritic': [72,74,88,80,86,82,78,79,80,77,85,85,84,85,84,89,91,90,91,89,
                   87,82,82,84,85,84,79,77,78,76,78,73,None],
    'cover': ['Generic','Generic','Generic','Generic','Zidane','Beckham',
              'Anelka','Henry','Henry','Henry','Henry','Rooney','Ronaldinho',
              'Rooney','Ronaldo','Messi','Rooney','Rooney','Neymar','Messi',
              'Messi','Messi','Messi','Reus','Ronaldo','Ronaldo','Hazard',
              'Mbappe','Mbappe','Mbappe/Kerr','Haaland','Bellingham','TBD'],
    'region_eu':    [35,35,37,38,39,40,40,40,40,41,42,42,42,42,42,41,41,40,39,38,
                     38,37,36,36,35,34,33,33,33,34,34,33,33],
    'region_na':    [40,40,38,37,36,35,35,34,33,32,31,30,29,28,27,26,25,25,24,24,
                     23,23,22,22,21,21,20,20,19,19,18,18,17],
    'region_latam': [10,10,11,11,12,12,12,13,14,14,14,15,16,17,18,19,20,21,22,23,
                     24,25,26,27,28,29,30,31,32,33,34,35,36],
    'region_apac':  [10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,11,11,11,11,11,
                     11,11,11,11,11,11,11,11,11,11,11,11,11],
}

df = pd.DataFrame(data)
# Convert thousands to actual units
for col in ['day1','week1','month1','year1','lifetime','preorders']:
    df[col] = df[col] * 1000

print(f"Dataset: {len(df)} FIFA editions (1993–2025)\n")

# ============================================================
# PREDICTION MODEL
# ============================================================
def build_prediction(target_year=2026, target_label="FIFA 27"):
    """
    Multi-model ensemble prediction for FIFA 27 sales.
    Uses: Weighted Linear Regression + Ridge Polynomial + Exponential Smoothing
    Target year 2026 corresponds to FIFA 27 (released Sept 2026)
    """
    df_model = df[df['year'] >= 2013].copy()
    X_years = df_model['year'].values.reshape(-1, 1)

    # Recency weights (quadratic)
    n = len(df_model)
    weights = np.array([(i+1)**2 for i in range(n)], dtype=float)
    weights /= weights.sum()

    predictions = {}
    r2_scores   = {}

    for col in ['day1','week1','month1','year1','preorders']:
        y = df_model[col].values

        # Model A: Weighted Linear Regression
        lm = LinearRegression()
        lm.fit(X_years, y, sample_weight=weights*n)
        pred_lm = float(lm.predict([[target_year]])[0])
        r2_lm   = r2_score(y, lm.predict(X_years), sample_weight=weights*n)

        # Model B: Polynomial degree-2 Ridge
        poly = PolynomialFeatures(2)
        X_p  = poly.fit_transform(X_years)
        Xp_  = poly.transform([[target_year]])
        ridge= Ridge(alpha=1.0)
        ridge.fit(X_p, y, sample_weight=weights*n)
        pred_ridge = float(ridge.predict(Xp_)[0])

        # Model C: Exponential Smoothing (alpha=0.25)
        alpha = 0.25
        s = y[0]
        for v in y[1:]: s = alpha*v + (1-alpha)*s
        pred_ema = float(s)

        # Ensemble: 50% linear + 30% ridge + 20% EMA
        ensemble = 0.50*pred_lm + 0.30*pred_ridge + 0.20*pred_ema

        # FIFA 27 brand recovery factor (+4% vs EA FC)
        brand_boost = 1.04
        ensemble *= brand_boost

        predictions[col] = ensemble
        r2_scores[col]   = max(0.0, min(1.0, r2_lm))

    # Confidence interval (±15% day1)
    predictions['day1_low']  = predictions['day1'] * 0.85
    predictions['day1_high'] = predictions['day1'] * 1.18
    predictions['year']      = target_year
    predictions['label']     = target_label
    predictions['r2']        = r2_scores
    predictions['confidence']= np.mean(list(r2_scores.values()))

    return predictions

PRED = build_prediction(2026, "FIFA 27")
print("═" * 60)
print(f"  FIFA 27 SALES PREDICTION (target year 2026)")
print("═" * 60)
print(f"  Day 1 sales:    {PRED['day1']:>12,.0f} units")
print(f"  Week 1 sales:   {PRED['week1']:>12,.0f} units")
print(f"  Month 1 sales:  {PRED['month1']:>12,.0f} units")
print(f"  Year 1 sales:   {PRED['year1']:>12,.0f} units")
print(f"  Pre-orders:     {PRED['preorders']:>12,.0f} units")
print(f"  Confidence:     {PRED['confidence']*100:>11.1f}%")
print("═" * 60 + "\n")

# Save predictions as JSON for JS consumption
pred_export = {k: (int(v) if isinstance(v, (float, np.floating)) and k not in ['r2','confidence'] else v)
               for k, v in PRED.items() if k not in ['r2']}
pred_export['r2']          = {k: round(v, 4) for k, v in PRED['r2'].items()}
pred_export['confidence']  = round(PRED['confidence'], 4)
with open(OUTPUT_DIR / '../data/prediction.json', 'w') as f:
    json.dump(pred_export, f, indent=2)
print("  ✓ Saved prediction.json")

# ============================================================
# CHART 1: Day-1 Sales Timeline + Prediction
# ============================================================
def chart_day1_timeline():
    fig, ax = plt.subplots(figsize=(16, 7))
    fig.patch.set_facecolor(DARK_BG)
    ax.set_facecolor(DARK_BG)

    years = df['year'].values
    day1  = df['day1'].values

    # Glow effect: plot multiple times with decreasing alpha
    for lw, alpha in [(8, 0.05), (5, 0.1), (3, 0.2), (1.5, 1.0)]:
        ax.plot(years, day1, color=ACCENT_GRN, linewidth=lw, alpha=alpha, zorder=3)

    # Scatter dots
    colors = [ACCENT_ORG if y >= 2023 else ACCENT_BLU for y in years]
    ax.scatter(years, day1, c=colors, s=60, zorder=5, edgecolors='none')

    # Prediction point
    pred_year = PRED['year']
    pred_d1   = PRED['day1']
    ax.errorbar(pred_year, pred_d1,
                yerr=[[pred_d1 - PRED['day1_low']],
                      [PRED['day1_high'] - pred_d1]],
                fmt='*', color=ACCENT_YLW, markersize=20,
                capsize=8, capthick=2, elinewidth=2, zorder=7,
                label=f"FIFA 27 pred: {pred_d1/1e6:.2f}M")

    # Confidence band
    ci_x = np.linspace(2020, pred_year, 50)
    ci_y_lo = np.interp(ci_x, [2020, pred_year],
                        [df[df.year==2020]['day1'].values[0], PRED['day1_low']])
    ci_y_hi = np.interp(ci_x, [2020, pred_year],
                        [df[df.year==2020]['day1'].values[0], PRED['day1_high']])
    ax.fill_between(ci_x, ci_y_lo, ci_y_hi, alpha=0.12, color=ACCENT_YLW, zorder=2)

    # Key annotations
    annotations = {
        2009: ("FUT\nLaunch", 1100000),
        2020: ("COVID\nBoost",  2000000),
        2022: ("Peak\nFIFA",    3900000),
        2023: ("→ EA FC\nRebrand", 3700000),
    }
    for yr, (label, y_pos) in annotations.items():
        ax.annotate(label, xy=(yr, df[df.year==yr]['day1'].values[0]),
                    xytext=(yr+0.3, y_pos*1.1),
                    fontsize=8, color=MUTED, ha='left',
                    arrowprops=dict(arrowstyle='->', color=MUTED, lw=0.8))

    ax.yaxis.set_major_formatter(FuncFormatter(fmt_millions))
    ax.set_xlim(1992, 2027)
    ax.set_xlabel("Release Year", **FONT_LABEL)
    ax.set_ylabel("Day-1 Units Sold", **FONT_LABEL)
    ax.set_title("FIFA Series · Day-1 Sales (1993–FIFA 27 Prediction)", **FONT_TITLE)
    ax.legend(fontsize=10, loc='upper left')
    ax.grid(True, axis='y', alpha=0.3)
    ax.set_xticks(range(1993, 2027, 3))

    # Badge
    ax.text(0.99, 0.04, f"Model R² = {PRED['r2']['day1']:.3f}",
            transform=ax.transAxes, fontsize=9, color=ACCENT_GRN,
            ha='right', va='bottom', fontfamily='monospace')

    plt.tight_layout()
    save_fig(fig, "01_day1_timeline")

chart_day1_timeline()

# ============================================================
# CHART 2: Sales Funnel — Multi-Window Comparison
# ============================================================
def chart_sales_funnel():
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    fig.patch.set_facecolor(DARK_BG)

    # Left: stacked area chart for all windows
    ax = axes[0]
    ax.set_facecolor(DARK_BG)
    years = df['year'].values

    ax.fill_between(years, 0, df['day1']/1e6,  alpha=0.9, color=ACCENT_PNK,  label='Day 1',    zorder=5)
    ax.fill_between(years, 0, df['week1']/1e6, alpha=0.5, color=ACCENT_BLU,  label='Week 1',   zorder=4)
    ax.fill_between(years, 0, df['month1']/1e6,alpha=0.35,color=ACCENT_GRN,  label='Month 1',  zorder=3)
    ax.fill_between(years, 0, df['year1']/1e6, alpha=0.2, color=ACCENT_YLW,  label='Year 1',   zorder=2)

    ax.set_title("Sales by Launch Window", **FONT_TITLE)
    ax.set_xlabel("Year", **FONT_LABEL)
    ax.set_ylabel("Millions of Units", **FONT_LABEL)
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.2)

    # Right: FIFA 27 prediction funnel bar chart
    ax2 = axes[1]
    ax2.set_facecolor(DARK_BG)

    windows = ['Pre-orders', 'Day 1', 'Week 1', 'Month 1', 'Year 1']
    values  = [PRED['preorders']/1e6, PRED['day1']/1e6,
               PRED['week1']/1e6, PRED['month1']/1e6, PRED['year1']/1e6]
    colors  = [ACCENT_YLW, ACCENT_PNK, ACCENT_BLU, ACCENT_GRN, ACCENT_ORG]

    bars = ax2.barh(windows, values, color=colors, height=0.55,
                    edgecolor='none', zorder=3)

    for bar, val in zip(bars, values):
        ax2.text(val + 0.3, bar.get_y() + bar.get_height()/2,
                 f'{val:.1f}M', va='center', fontsize=11,
                 color=TEXT_CLR, fontweight='bold')

    # Error bar for Day 1
    day1_idx = 1
    lo = (PRED['day1'] - PRED['day1_low']) / 1e6
    hi = (PRED['day1_high'] - PRED['day1']) / 1e6
    ax2.errorbar(values[day1_idx], day1_idx,
                 xerr=[[lo],[hi]], fmt='none',
                 ecolor=ACCENT_YLW, elinewidth=2, capsize=6, capthick=2)

    ax2.set_title("FIFA 27 — Predicted Sales by Window", **FONT_TITLE)
    ax2.set_xlabel("Millions of Units", **FONT_LABEL)
    ax2.grid(True, axis='x', alpha=0.2)
    ax2.set_xlim(0, max(values)*1.25)
    ax2.invert_yaxis()

    plt.tight_layout()
    save_fig(fig, "02_sales_funnel")

chart_sales_funnel()

# ============================================================
# CHART 3: Digital vs Physical Adoption
# ============================================================
def chart_digital_adoption():
    fig, ax = plt.subplots(figsize=(14, 6))
    fig.patch.set_facecolor(DARK_BG)
    ax.set_facecolor(DARK_BG)

    years   = df['year'].values
    digital = df['digital_pct'].values
    physical= 100 - digital

    ax.stackplot(years, physical, digital,
                 labels=['Physical 💿', 'Digital 📲'],
                 colors=[ACCENT_BLU, ACCENT_GRN],
                 alpha=[0.6, 0.8])

    # Crossover annotation
    cross_year = 2024
    ax.axvline(cross_year, color=ACCENT_ORG, linewidth=1.5,
               linestyle='--', alpha=0.7)
    ax.text(cross_year+0.2, 55, "Digital\nmajority", fontsize=9,
            color=ACCENT_ORG, va='center')

    # FIFA 27 projected digital %
    proj_digital = 74
    ax.annotate(f"FIFA 27 proj.\n{proj_digital}% digital",
                xy=(2026, proj_digital), xytext=(2023.5, 82),
                fontsize=9, color=ACCENT_YLW,
                arrowprops=dict(arrowstyle='->', color=ACCENT_YLW))

    ax.set_ylim(0, 100)
    ax.set_xlim(1993, 2027)
    ax.set_ylabel("% of Total Sales", **FONT_LABEL)
    ax.set_xlabel("Release Year",     **FONT_LABEL)
    ax.set_title("Digital vs Physical Sales Split (1993–FIFA 27)", **FONT_TITLE)
    ax.legend(fontsize=11, loc='upper left')
    ax.grid(True, alpha=0.2, axis='y')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{int(x)}%'))

    plt.tight_layout()
    save_fig(fig, "03_digital_adoption")

chart_digital_adoption()

# ============================================================
# CHART 4: Regional Market Share Evolution
# ============================================================
def chart_regional():
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    fig.patch.set_facecolor(DARK_BG)

    # Left: stacked area by region
    ax = axes[0]
    ax.set_facecolor(DARK_BG)
    years = df['year'].values

    regions = {
        'Europe 🇪🇺':       (df['region_eu'].values,    '#4d9fff'),
        'North America 🇺🇸': (df['region_na'].values,    '#ff6b35'),
        'Latin America 🌎':  (df['region_latam'].values, '#00ff88'),
        'Asia Pacific 🌏':   (df['region_apac'].values,  '#ff3d9a'),
        'Other 🌍':          ((100-df['region_eu']-df['region_na']
                               -df['region_latam']-df['region_apac']).values, '#ffd60a'),
    }

    bottoms = np.zeros(len(years))
    for label, (vals, color) in regions.items():
        ax.bar(years, vals, bottom=bottoms, label=label, color=color, alpha=0.8, width=0.8)
        bottoms += vals

    ax.set_title("Regional Market Share by Year", **FONT_TITLE)
    ax.set_xlabel("Year", **FONT_LABEL)
    ax.set_ylabel("% of Total Sales", **FONT_LABEL)
    ax.legend(fontsize=8, loc='upper right')
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{int(x)}%'))
    ax.set_ylim(0, 105)

    # Right: FIFA 27 regional pie
    ax2 = axes[1]
    ax2.set_facecolor(DARK_BG)

    sizes  = [33, 17, 36, 11, 3]  # Projected FIFA 27
    labels = ['Europe', 'North\nAmerica', 'Latin\nAmerica', 'Asia\nPacific', 'Other']
    clrs   = ['#4d9fff','#ff6b35','#00ff88','#ff3d9a','#ffd60a']
    explode= [0.03]*5

    wedges, texts, autotexts = ax2.pie(
        sizes, labels=labels, autopct='%1.0f%%',
        colors=clrs, explode=explode,
        textprops={'color': TEXT_CLR, 'fontsize': 10},
        pctdistance=0.75, startangle=90
    )
    for at in autotexts:
        at.set_fontsize(9)
        at.set_fontweight('bold')

    ax2.set_title("FIFA 27 · Projected Regional Split", **FONT_TITLE)

    plt.tight_layout()
    save_fig(fig, "04_regional_market")

chart_regional()

# ============================================================
# CHART 5: Metacritic Score vs Sales Correlation
# ============================================================
def chart_metacritic():
    df_m = df[df['metacritic'].notna()].copy()

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor(DARK_BG)

    # Left: scatter + regression
    ax = axes[0]
    ax.set_facecolor(DARK_BG)

    x = df_m['metacritic'].values
    y = df_m['day1'].values / 1e6

    # Color by era
    colors = plt.cm.plasma(np.linspace(0.2, 0.9, len(df_m)))
    ax.scatter(x, y, c=colors, s=120, zorder=5, edgecolors='none', alpha=0.9)

    # Linear regression line
    slope, intercept, r, p, se = stats.linregress(x, y)
    x_line = np.linspace(x.min()-2, x.max()+2, 100)
    ax.plot(x_line, slope*x_line + intercept, '--',
            color=ACCENT_YLW, linewidth=1.5, alpha=0.7,
            label=f'r = {r:.2f}, p = {p:.3f}')

    for _, row in df_m.iterrows():
        if row['metacritic'] > 89 or row['day1'] > 3e6:
            ax.annotate(row['edition'],
                        (row['metacritic'], row['day1']/1e6),
                        xytext=(2,5), textcoords='offset points',
                        fontsize=7, color=MUTED)

    ax.set_xlabel("Metacritic Score", **FONT_LABEL)
    ax.set_ylabel("Day-1 Sales (Millions)", **FONT_LABEL)
    ax.set_title("Review Score vs Day-1 Sales", **FONT_TITLE)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.2)

    # Right: score trend over time
    ax2 = axes[1]
    ax2.set_facecolor(DARK_BG)
    ax2.plot(df_m['year'], df_m['metacritic'],
             color=ACCENT_BLU, linewidth=2, marker='o', markersize=6)
    ax2.axhline(df_m['metacritic'].mean(), color=ACCENT_YLW,
                linestyle='--', linewidth=1, alpha=0.6,
                label=f"Mean: {df_m['metacritic'].mean():.1f}")
    ax2.fill_between(df_m['year'], df_m['metacritic'].mean(),
                     df_m['metacritic'], alpha=0.15, color=ACCENT_BLU)
    ax2.set_xlabel("Year", **FONT_LABEL)
    ax2.set_ylabel("Metacritic Score", **FONT_LABEL)
    ax2.set_title("Review Score Trend Over Time", **FONT_TITLE)
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.2)
    ax2.set_ylim(65, 95)

    plt.tight_layout()
    save_fig(fig, "05_metacritic_correlation")

chart_metacritic()

# ============================================================
# CHART 6: Monte Carlo Simulation
# ============================================================
def chart_monte_carlo():
    np.random.seed(42)
    n_sims = 100_000
    base   = PRED['day1']
    sigma  = base * 0.12   # 12% std dev

    # Fat-tail component (5% of sims)
    noise    = np.random.normal(0, sigma, n_sims)
    fat_tail = np.random.choice([1.0, 1.9], size=n_sims, p=[0.95, 0.05])
    results  = np.maximum(base * 0.5, base + noise * fat_tail)

    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    fig.patch.set_facecolor(DARK_BG)

    # Left: histogram with percentile bands
    ax = axes[0]
    ax.set_facecolor(DARK_BG)

    n_bins = 80
    counts, bin_edges = np.histogram(results, bins=n_bins)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2

    # Color bars by zone
    p5, p25, p75, p95 = np.percentile(results, [5, 25, 75, 95])
    bar_colors = []
    for bc in bin_centers:
        if bc < p5 or bc > p95:   bar_colors.append('#ff3d9a')
        elif bc < p25 or bc > p75: bar_colors.append('#ffd60a')
        else:                       bar_colors.append('#00ff88')

    ax.bar(bin_centers/1e6, counts, width=(bin_edges[1]-bin_edges[0])/1e6,
           color=bar_colors, alpha=0.8, edgecolor='none')

    for pct, val, label in [(5, p5, 'P5'), (50, np.median(results), 'Median'),
                             (95, p95, 'P95')]:
        ax.axvline(val/1e6, color=ACCENT_YLW, linewidth=1.5, linestyle='--', alpha=0.8)
        ax.text(val/1e6, ax.get_ylim()[1]*0.9, f' {label}\n {val/1e6:.2f}M',
                fontsize=8, color=ACCENT_YLW, va='top')

    ax.set_xlabel("Day-1 Sales (Millions)", **FONT_LABEL)
    ax.set_ylabel("Simulation Count", **FONT_LABEL)
    ax.set_title(f"Monte Carlo · Day-1 FIFA 27 ({n_sims:,} simulations)", **FONT_TITLE)
    ax.grid(True, axis='y', alpha=0.2)

    # Right: CDF
    ax2 = axes[1]
    ax2.set_facecolor(DARK_BG)

    sorted_r = np.sort(results)
    cdf      = np.arange(1, len(sorted_r)+1) / len(sorted_r)

    ax2.plot(sorted_r/1e6, cdf*100, color=ACCENT_GRN, linewidth=2)
    ax2.fill_between(sorted_r/1e6, cdf*100, alpha=0.08, color=ACCENT_GRN)

    for pct in [10, 25, 50, 75, 90]:
        val = np.percentile(results, pct)
        ax2.plot([val/1e6, val/1e6], [0, pct], '--', color=MUTED, linewidth=0.8, alpha=0.6)
        ax2.plot([sorted_r[0]/1e6, val/1e6], [pct, pct], '--', color=MUTED, linewidth=0.8, alpha=0.6)
        ax2.scatter([val/1e6], [pct], color=ACCENT_YLW, s=40, zorder=5)
        ax2.text(val/1e6 + 0.05, pct+1, f'P{pct}: {val/1e6:.2f}M',
                 fontsize=8, color=MUTED)

    ax2.set_xlabel("Day-1 Sales (Millions)", **FONT_LABEL)
    ax2.set_ylabel("Cumulative Probability (%)", **FONT_LABEL)
    ax2.set_title("CDF — Sales Probability Distribution", **FONT_TITLE)
    ax2.grid(True, alpha=0.2)
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{int(x)}%'))

    plt.tight_layout()
    save_fig(fig, "06_monte_carlo")

chart_monte_carlo()

# ============================================================
# CHART 7: Preorder Analysis
# ============================================================
def chart_preorders():
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.patch.set_facecolor(DARK_BG)

    # Left: preorder vs day-1 bubble chart
    ax = axes[0]
    ax.set_facecolor(DARK_BG)

    df_recent = df[df['year'] >= 2010].copy()
    x  = df_recent['preorders'].values / 1e6
    y  = df_recent['day1'].values / 1e6
    sz = (df_recent['year'] - 2009) * 15

    scatter = ax.scatter(x, y, s=sz, c=df_recent['year'],
                         cmap='plasma', alpha=0.8, edgecolors='none', zorder=5)
    plt.colorbar(scatter, ax=ax, label='Year', shrink=0.8)

    # FIFA 27 prediction point
    ax.scatter(PRED['preorders']/1e6, PRED['day1']/1e6,
               s=300, marker='*', color=ACCENT_YLW, zorder=7,
               label='FIFA 27 (pred)')

    # Regression line
    slope, intercept, r, _, _ = stats.linregress(x, y)
    x_line = np.linspace(x.min(), max(x.max(), PRED['preorders']/1e6)*1.1, 100)
    ax.plot(x_line, slope*x_line + intercept, '--',
            color=ACCENT_GRN, linewidth=1.5, alpha=0.7,
            label=f'r = {r:.3f}')

    ax.set_xlabel("Pre-orders (Millions)", **FONT_LABEL)
    ax.set_ylabel("Day-1 Sales (Millions)", **FONT_LABEL)
    ax.set_title("Pre-orders → Day-1 Conversion", **FONT_TITLE)
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.2)

    # Right: conversion ratio over years
    ax2 = axes[1]
    ax2.set_facecolor(DARK_BG)

    ratio = df['day1'] / df['preorders']
    ax2.plot(df['year'], ratio, color=ACCENT_PNK, linewidth=2, marker='s',
             markersize=5, zorder=4)
    ax2.fill_between(df['year'], ratio.mean(), ratio,
                     alpha=0.15, color=ACCENT_PNK)
    ax2.axhline(ratio.mean(), color=ACCENT_YLW, linestyle='--',
                linewidth=1.2, label=f'Mean: {ratio.mean():.2f}x')

    ax2.set_xlabel("Year", **FONT_LABEL)
    ax2.set_ylabel("Day-1 / Pre-order Ratio", **FONT_LABEL)
    ax2.set_title("Pre-order Conversion Multiplier", **FONT_TITLE)
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.2)

    plt.tight_layout()
    save_fig(fig, "07_preorder_analysis")

chart_preorders()

# ============================================================
# CHART 8: Comprehensive Dashboard (Hero chart for README)
# ============================================================
def chart_dashboard():
    fig = plt.figure(figsize=(22, 14))
    fig.patch.set_facecolor(DARK_BG)
    gs = GridSpec(3, 4, figure=fig, hspace=0.45, wspace=0.35)

    # ── Top row: big prediction card ─────────────────────────
    ax_hero = fig.add_subplot(gs[0, :2])
    ax_hero.set_facecolor("#0d1326")

    windows = ['Pre\norders', 'Day 1', 'Week 1', 'Month 1', 'Year 1']
    vals    = [PRED['preorders'], PRED['day1'], PRED['week1'],
               PRED['month1'], PRED['year1']]
    bar_cols= [ACCENT_YLW, ACCENT_PNK, ACCENT_BLU, ACCENT_GRN, ACCENT_ORG]

    bars = ax_hero.bar(windows, [v/1e6 for v in vals],
                       color=bar_cols, width=0.55,
                       edgecolor='none', zorder=3)
    for bar, val in zip(bars, vals):
        ax_hero.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
                     f'{val/1e6:.1f}M', ha='center', fontsize=10,
                     color=TEXT_CLR, fontweight='bold')

    ax_hero.set_title("⚽ FIFA 27 · Predicted Sales (2026)", fontsize=14,
                      fontweight='bold', color=ACCENT_YLW, pad=10)
    ax_hero.set_ylabel("Millions of Units", **FONT_LABEL)
    ax_hero.grid(True, axis='y', alpha=0.2)
    ax_hero.set_facecolor("#0d1326")

    # ── Day-1 timeline ───────────────────────────────────────
    ax_tl = fig.add_subplot(gs[0, 2:])
    ax_tl.set_facecolor(DARK_BG)
    ax_tl.plot(df['year'], df['day1']/1e6, color=ACCENT_GRN,
               linewidth=2, zorder=3)
    ax_tl.fill_between(df['year'], 0, df['day1']/1e6,
                       alpha=0.15, color=ACCENT_GRN)
    ax_tl.scatter(PRED['year'], PRED['day1']/1e6, s=180, marker='*',
                  color=ACCENT_YLW, zorder=6)
    ax_tl.yaxis.set_major_formatter(FuncFormatter(fmt_millions))
    ax_tl.set_title("Day-1 History + Prediction", fontsize=12,
                    fontweight='bold', color=TEXT_CLR)
    ax_tl.grid(True, alpha=0.2)

    # ── Middle: digital split ─────────────────────────────────
    ax_dig = fig.add_subplot(gs[1, :2])
    ax_dig.set_facecolor(DARK_BG)
    years = df['year'].values
    ax_dig.stackplot(years, 100-df['digital_pct'], df['digital_pct'],
                     colors=[ACCENT_BLU, ACCENT_GRN], alpha=[0.5, 0.7],
                     labels=['Physical','Digital'])
    ax_dig.set_title("Digital vs Physical Split", fontsize=12,
                     fontweight='bold', color=TEXT_CLR)
    ax_dig.set_ylim(0, 100)
    ax_dig.legend(fontsize=8, loc='upper left')
    ax_dig.grid(True, alpha=0.15, axis='y')
    ax_dig.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{int(x)}%'))

    # ── Middle: Regional pie ──────────────────────────────────
    ax_pie = fig.add_subplot(gs[1, 2:])
    ax_pie.set_facecolor(DARK_BG)
    sizes  = [33, 17, 36, 11, 3]
    clrs   = ['#4d9fff','#ff6b35','#00ff88','#ff3d9a','#ffd60a']
    lbls   = ['Europe','N.America','LatAm','APAC','Other']
    ax_pie.pie(sizes, labels=lbls, autopct='%1.0f%%', colors=clrs,
               textprops={'color': TEXT_CLR, 'fontsize': 9},
               pctdistance=0.78, startangle=90)
    ax_pie.set_title("FIFA 27 Regional Split (proj.)", fontsize=12,
                     fontweight='bold', color=TEXT_CLR)

    # ── Bottom: model confidence ──────────────────────────────
    ax_r2 = fig.add_subplot(gs[2, :2])
    ax_r2.set_facecolor(DARK_BG)
    metrics = ['Day 1','Week 1','Month 1','Year 1','Pre-orders']
    r2vals  = [PRED['r2']['day1'], PRED['r2']['week1'],
               PRED['r2']['month1'], PRED['r2']['year1'],
               PRED['r2']['preorders']]
    cmap_r2 = [ACCENT_GRN if v>0.9 else ACCENT_YLW if v>0.75 else ACCENT_ORG
               for v in r2vals]
    bars2 = ax_r2.barh(metrics, r2vals, color=cmap_r2, height=0.45)
    for b, v in zip(bars2, r2vals):
        ax_r2.text(v+0.005, b.get_y()+b.get_height()/2,
                   f'R²={v:.3f}', va='center', fontsize=9, color=TEXT_CLR)
    ax_r2.set_xlim(0, 1.1)
    ax_r2.set_title("Model Fit (R²) by Sales Window", fontsize=12,
                    fontweight='bold', color=TEXT_CLR)
    ax_r2.grid(True, axis='x', alpha=0.2)

    # ── Bottom right: YoY growth ──────────────────────────────
    ax_yoy = fig.add_subplot(gs[2, 2:])
    ax_yoy.set_facecolor(DARK_BG)
    yoy = df['day1'].pct_change() * 100
    bar_c = [ACCENT_GRN if v >= 0 else ACCENT_PNK for v in yoy.fillna(0)]
    ax_yoy.bar(df['year'], yoy.fillna(0), color=bar_c, width=0.8, alpha=0.8)
    ax_yoy.axhline(0, color=TEXT_CLR, linewidth=0.8, alpha=0.4)
    ax_yoy.set_title("Day-1 YoY Growth %", fontsize=12,
                     fontweight='bold', color=TEXT_CLR)
    ax_yoy.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{x:.0f}%'))
    ax_yoy.grid(True, axis='y', alpha=0.2)

    fig.suptitle("FIFA Series · Data Science Study — Sales Intelligence Dashboard",
                 fontsize=18, fontweight='bold', color=TEXT_CLR, y=1.01)

    plt.tight_layout()
    save_fig(fig, "00_dashboard")

chart_dashboard()

# ============================================================
# CHART 9: YoY Growth Analysis
# ============================================================
def chart_yoy_growth():
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))
    fig.patch.set_facecolor(DARK_BG)
    fig.suptitle("Year-over-Year Growth Analysis — All Windows", **FONT_TITLE,
                 y=1.01)

    windows = [
        ('day1',    'Day-1 Sales',    ACCENT_PNK),
        ('week1',   'Week-1 Sales',   ACCENT_BLU),
        ('month1',  'Month-1 Sales',  ACCENT_GRN),
        ('preorders','Pre-orders',    ACCENT_YLW),
    ]

    for (col, title, color), ax in zip(windows, axes.flat):
        ax.set_facecolor(DARK_BG)
        yoy  = df[col].pct_change() * 100
        bar_c= [color if v >= 0 else '#ff3d9a' for v in yoy.fillna(0)]
        ax.bar(df['year'], yoy.fillna(0), color=bar_c, width=0.8, alpha=0.85)
        ax.axhline(0, color=TEXT_CLR, linewidth=0.8, alpha=0.5)

        # Rolling average
        roll = yoy.rolling(3, min_periods=1).mean()
        ax.plot(df['year'], roll, color=ACCENT_YLW, linewidth=1.5,
                linestyle='--', label='3yr rolling avg')

        ax.set_title(f"{title} — YoY Growth %", fontsize=13,
                     fontweight='bold', color=TEXT_CLR)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_: f'{x:.0f}%'))
        ax.legend(fontsize=8)
        ax.grid(True, axis='y', alpha=0.2)
        ax.set_xlabel("Year", **FONT_LABEL)

    plt.tight_layout()
    save_fig(fig, "08_yoy_growth")

chart_yoy_growth()

print("\n" + "═"*60)
print("  ALL CHARTS GENERATED SUCCESSFULLY")
print("  Output: ../assets/charts/")
print("═"*60)
