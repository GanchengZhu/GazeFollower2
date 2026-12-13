"""
Analysis & Nature-Style Publication Figures for Prosaccade / Antisaccade (Gap & Overlap)
Input : 001_antisaccade_gaze.xlsx (sheet: GazeData)
Output:
  - 001_antisaccade_trial_metrics.csv
  - fig1_antisaccade_nature.png / .pdf
  - fig2_spatial_qc_nature.png / .pdf
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import Ellipse
from scipy import stats

# =============================================================================
# 1. Nature Publishing Group (NPG) Visual Style Configuration
# =============================================================================
NPG = {
    'red':    '#E64B35',  # Vermilion Red
    'cyan':   '#4DBBD5',  # Sky Cyan
    'teal':   '#00A087',  # Emerald Teal
    'navy':   '#3C5488',  # Deep Navy
    'salmon': '#F39B7F',  # Warm Salmon
    'slate':  '#8491B4',  # Muted Slate
    'mint':   '#91D1C2',  # Soft Mint
    'dark':   '#2B2D42',  # Charcoal Text
    'gray':   '#6C757D',  # Neutral Gray
    'light':  '#F1F3F5',  # Subtle Shading
}

plt.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 9.5,
    'axes.titlesize': 10.5,
    'axes.titleweight': 'bold',
    'axes.labelsize': 9.5,
    'axes.labelweight': 'bold',
    'axes.linewidth': 0.9,
    'axes.edgecolor': '#222222',
    'axes.labelcolor': '#111111',
    'xtick.labelsize': 8.5,
    'ytick.labelsize': 8.5,
    'xtick.direction': 'out',
    'ytick.direction': 'out',
    'xtick.major.width': 0.85,
    'ytick.major.width': 0.85,
    'xtick.major.size': 3.5,
    'ytick.major.size': 3.5,
    'legend.frameon': False,
    'legend.fontsize': 8.2,
    'figure.dpi': 300,
    'savefig.dpi': 300,
    'pdf.fonttype': 42,
    'ps.fonttype': 42,
})

# =============================================================================
# 2. Load Data & Extract Trial-Level Eye-Tracking Metrics
# =============================================================================
INPUT_FILE = '001_antisaccade_gaze.xlsx'
df = pd.read_excel(INPUT_FILE, sheet_name='GazeData')

t_all = df['timestamp'].values.astype(float)
x_all = df['gaze_x'].values.astype(float)
y_all = df['gaze_y'].values.astype(float)
trig_all = df['trigger'].values.astype(int)

dt_ms = np.diff(t_all)
fps_est = 1000.0 / np.median(dt_ms)

TARGET_MAP = {
    201: ('Prosaccade', 'Gap', 'Left'),
    202: ('Prosaccade', 'Gap', 'Right'),
    203: ('Prosaccade', 'Overlap', 'Left'),
    204: ('Prosaccade', 'Overlap', 'Right'),
    211: ('Antisaccade', 'Gap', 'Left'),
    212: ('Antisaccade', 'Gap', 'Right'),
    213: ('Antisaccade', 'Overlap', 'Left'),
    214: ('Antisaccade', 'Overlap', 'Right'),
}

fix_idxs = np.where(trig_all == 100)[0]
tgt_idxs = np.where(np.isin(trig_all, list(TARGET_MAP.keys())))[0]
end_idxs = np.where(trig_all == 250)[0]

assert len(fix_idxs) == 32 and len(tgt_idxs) == 32 and len(end_idxs) == 32, 'Expected 32 complete trials.'

SACCADE_THRESH_PX = 100.0
ANTICIPATORY_MS = 80.0
FIX_BREAK_PX = 100.0

# Common time grid for trial-averaged trajectories (-200 to +800 ms, 10 ms step)
T_GRID = np.arange(-200.0, 801.0, 10.0)

trial_rows = []
traj_goal_list = []
fix_points = []
land_left_points = []
land_right_points = []

for i, (fi, ti, ei) in enumerate(zip(fix_idxs, tgt_idxs, end_idxs), start=1):
    code = int(trig_all[ti])
    task, paradigm, side = TARGET_MAP[code]
    t0 = t_all[ti]

    # Fixation baseline: +300 to +850 ms after fixation onset
    base_mask = (t_all >= t_all[fi] + 300.0) & (t_all <= t_all[fi] + 850.0)
    x0 = float(np.median(x_all[base_mask]))
    y0 = float(np.median(y_all[base_mask]))
    fix_points.append((x0, y0))

    # Direction signs: Left = -1, Right = +1
    stim_dir = -1.0 if side == 'Left' else 1.0
    goal_dir = stim_dir if task == 'Prosaccade' else -stim_dir

    # Interpolated trajectory on common grid (-200 to +800 ms)
    win_mask = (t_all >= t0 - 250.0) & (t_all <= t0 + 900.0)
    tw = t_all[win_mask] - t0
    dxw = (x_all[win_mask] - x0) * goal_dir
    interp_dx = np.interp(T_GRID, tw, dxw)
    traj_goal_list.append(interp_dx)

    # Check fixation break at target onset (t = 0)
    dx_at_zero = float(x_all[ti] - x0)
    is_fix_break = abs(dx_at_zero) >= FIX_BREAK_PX

    # Post-target window [0, 1000] ms
    post_mask = (t_all >= t0) & (t_all <= t0 + 1000.0)
    tp = t_all[post_mask] - t0
    dx = x_all[post_mask] - x0
    dy = y_all[post_mask] - y0

    # Landing coordinates in stable post-saccade window [550, 900] ms
    land_mask = (tp >= 550.0) & (tp <= 900.0)
    land_x = float(np.median(x_all[post_mask][land_mask]))
    land_y = float(np.median(y_all[post_mask][land_mask]))
    if goal_dir < 0:
        land_left_points.append((land_x, land_y))
    else:
        land_right_points.append((land_x, land_y))

    # First crossing of +/- SACCADE_THRESH_PX after target onset
    cross = np.where(np.abs(dx) >= SACCADE_THRESH_PX)[0]
    srt = np.nan
    first_dir = 0.0
    if len(cross) > 0:
        ci = cross[0]
        if ci > 0 and abs(dx[ci - 1]) < SACCADE_THRESH_PX:
            frac = (SACCADE_THRESH_PX - abs(dx[ci - 1])) / (abs(dx[ci]) - abs(dx[ci - 1]))
            srt = float(tp[ci - 1] + frac * (tp[ci] - tp[ci - 1]))
        else:
            srt = float(tp[ci])
        first_dir = float(np.sign(dx[ci]))

    # Peak horizontal velocity (px/s)
    vx = np.gradient(dx, tp / 1000.0) if len(tp) >= 3 else np.array([0.0])
    peak_vel = float(np.max(np.abs(vx)))

    # Maximum excursions toward goal vs error direction
    max_goal = float(np.max(dx * goal_dir))
    max_err = float(np.max(dx * (-goal_dir)))

    # Outcome classification & self-correction latency
    correction_srt = np.nan
    if is_fix_break:
        outcome = 'Anticipatory / Fixation Break'
    elif np.isnan(srt):
        outcome = 'No Saccade'
    elif srt < ANTICIPATORY_MS:
        outcome = 'Anticipatory / Fixation Break'
    elif first_dir == goal_dir:
        outcome = 'Correct'
    else:
        # Directional error: check if self-corrected toward goal (>= +200 px)
        corr_idx = np.where((tp > srt) & ((dx * goal_dir) >= 200.0))[0]
        if len(corr_idx) > 0:
            outcome = 'Self-Corrected Error'
            cc = corr_idx[0]
            if cc > 0 and (dx[cc - 1] * goal_dir) < 200.0:
                frac = (200.0 - dx[cc - 1] * goal_dir) / (dx[cc] * goal_dir - dx[cc - 1] * goal_dir)
                correction_srt = float(tp[cc - 1] + frac * (tp[cc] - tp[cc - 1]))
            else:
                correction_srt = float(tp[cc])
        else:
            outcome = 'Uncorrected Error'

    trial_rows.append({
        'trial': i,
        'block': 1 if task == 'Prosaccade' else 2,
        'task': task,
        'paradigm': paradigm,
        'target_side': side,
        'trigger': code,
        'baseline_x': round(x0, 2),
        'baseline_y': round(y0, 2),
        'dx_at_onset': round(dx_at_zero, 2),
        'srt_ms': round(srt, 2) if not np.isnan(srt) else np.nan,
        'correction_ms': round(correction_srt, 2) if not np.isnan(correction_srt) else np.nan,
        'peak_vel_px_s': round(peak_vel, 1),
        'max_goal_dx': round(max_goal, 1),
        'max_err_dx': round(max_err, 1),
        'land_x': round(land_x, 2),
        'land_y': round(land_y, 2),
        'outcome': outcome,
    })

trials_df = pd.DataFrame(trial_rows)
traj_mat = np.vstack(traj_goal_list)
trials_df.to_csv('001_antisaccade_trial_metrics.csv', index=False, encoding='utf-8-sig')

# =============================================================================
# 3. Print Comprehensive Statistical Report
# =============================================================================
print('=== DATASET & QC SUMMARY ===')
print(f'Total frames: {len(df)} | Duration: {(t_all[-1]-t_all[0])/1000:.2f} s | Median FPS: {fps_est:.2f} Hz')
print(f'Fixation stability (median baseline X): {np.median(trials_df["baseline_x"]):.1f} +/- {np.std(trials_df["baseline_x"]):.1f} px')
print(f'Outcome counts:\n{trials_df["outcome"].value_counts()}\n')

print('=== CONDITION SUMMARY (REACTIVE TRIALS) ===')
for task in ['Prosaccade', 'Antisaccade']:
    for paradigm in ['Gap', 'Overlap']:
        sub = trials_df[(trials_df['task'] == task) & (trials_df['paradigm'] == paradigm)]
        valid = sub[sub['outcome'].isin(['Correct', 'Self-Corrected Error', 'Uncorrected Error'])]
        corr = sub[sub['outcome'] == 'Correct']
        err = sub[sub['outcome'] == 'Self-Corrected Error']
        acc_all = len(corr) / len(sub) * 100
        acc_valid = len(corr) / len(valid) * 100 if len(valid) else 0
        print(
            f'{task:11s} | {paradigm:7s} | n={len(sub)}, valid={len(valid)}, correct={len(corr)} '
            f'({acc_valid:5.1f}% valid / {acc_all:5.1f}% all), self-corr err={len(err)} | '
            f'Correct SRT: {corr["srt_ms"].mean():.1f} +/- {corr["srt_ms"].std():.1f} ms '
            f'(median {corr["srt_ms"].median():.1f} ms)'
        )

# Statistical comparisons on valid correct SRT
def compare_groups(name, a, b):
    u_stat, p_u = stats.mannwhitneyu(a, b, alternative='two-sided')
    t_stat, p_t = stats.ttest_ind(a, b, equal_var=False)
    print(f'{name}: diff = {np.mean(b)-np.mean(a):+.1f} ms | Welch t={t_stat:.2f}, p={p_t:.4f} | Mann-Whitney U={u_stat:.1f}, p={p_u:.4f}')

pro_gap = trials_df[(trials_df['task']=='Prosaccade') & (trials_df['paradigm']=='Gap') & (trials_df['outcome']=='Correct')]['srt_ms'].values
pro_ovl = trials_df[(trials_df['task']=='Prosaccade') & (trials_df['paradigm']=='Overlap') & (trials_df['outcome']=='Correct')]['srt_ms'].values
ant_gap = trials_df[(trials_df['task']=='Antisaccade') & (trials_df['paradigm']=='Gap') & (trials_df['outcome']=='Correct')]['srt_ms'].values
ant_ovl = trials_df[(trials_df['task']=='Antisaccade') & (trials_df['paradigm']=='Overlap') & (trials_df['outcome']=='Correct')]['srt_ms'].values

print('\n=== STATISTICAL TESTS (TRIAL-LEVEL, SINGLE SUBJECT N=1) ===')
compare_groups('Prosaccade Gap Effect (Overlap - Gap)', pro_gap, pro_ovl)
compare_groups('Antisaccade Gap Effect (Overlap - Gap)', ant_gap, ant_ovl)
compare_groups('Antisaccade Cost in Overlap (Anti - Pro)', pro_ovl, ant_ovl)
compare_groups('Antisaccade Cost Overall (Anti - Pro)', np.concatenate([pro_gap, pro_ovl]), np.concatenate([ant_gap, ant_ovl]))
compare_groups('Gap Effect Overall (Overlap - Gap)', np.concatenate([pro_gap, ant_gap]), np.concatenate([pro_ovl, ant_ovl]))

err_anti = trials_df[(trials_df['task']=='Antisaccade') & (trials_df['outcome']=='Self-Corrected Error')]
print(f'\nAntisaccade Self-Corrected Errors (n={len(err_anti)}): '
      f'Error SRT = {err_anti["srt_ms"].mean():.1f} +/- {err_anti["srt_ms"].std():.1f} ms | '
      f'Correction Latency = {err_anti["correction_ms"].mean():.1f} +/- {err_anti["correction_ms"].std():.1f} ms | '
      f'Reversal Interval = {(err_anti["correction_ms"]-err_anti["srt_ms"]).mean():.1f} ms')

# =============================================================================
# 4. Figure 1: Main Nature-Style 4-Panel Results Figure (A, B, C, D)
# =============================================================================
fig, axes = plt.subplots(2, 2, figsize=(11.2, 8.6), constrained_layout=False)
fig.subplots_adjust(left=0.075, right=0.975, top=0.92, bottom=0.08, wspace=0.26, hspace=0.34)
fig.patch.set_facecolor('white')

def style_ax(ax):
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.set_facecolor('white')

def add_panel_label(ax, letter):
    ax.text(-0.12, 1.07, letter, transform=ax.transAxes,
            fontsize=14, fontweight='bold', color='#111111', va='top', ha='left')

# -----------------------------------------------------------------------------
# Panel A: Goal-Aligned Horizontal Gaze Trajectories (Correct Trials, Mean +/- SEM)
# -----------------------------------------------------------------------------
ax = axes[0, 0]
style_ax(ax)
add_panel_label(ax, 'a')

# Subtle temporal windows
ax.axvspan(-200, 0, color='#E9ECEF', alpha=0.65, zorder=0)
ax.axvspan(0, 200, color='#EDF2FB', alpha=0.55, zorder=0)
ax.axvline(0, color='#222222', ls='--', lw=1.0, zorder=1)
ax.axhline(0, color='#ADB5BD', ls=':', lw=0.8, zorder=1)
ax.axhline(100, color='#CED4DA', ls='-.', lw=0.75, zorder=1)

ax.text(-100, 560, 'Gap\n(−200–0 ms)', ha='center', va='top', fontsize=7.5, color='#495057')
ax.text(100, 560, 'Overlap\n(0–200 ms)', ha='center', va='top', fontsize=7.5, color=NPG['navy'])
ax.text(790, 112, '100 px threshold', ha='right', va='bottom', fontsize=7.2, color='#868E96')

cond_styles = [
    ('Prosaccade',  'Gap',     NPG['cyan'],   '-',  'Prosaccade · Gap'),
    ('Prosaccade',  'Overlap', NPG['navy'],   '-',  'Prosaccade · Overlap'),
    ('Antisaccade', 'Gap',     NPG['red'],    '--', 'Antisaccade · Gap'),
    ('Antisaccade', 'Overlap', NPG['teal'],   '-',  'Antisaccade · Overlap'),
]

for task, paradigm, color, ls, label in cond_styles:
    idx = trials_df.index[(trials_df['task']==task) & (trials_df['paradigm']==paradigm) & (trials_df['outcome']=='Correct')].values
    mat = traj_mat[idx]
    mean_tr = np.mean(mat, axis=0)
    sem_tr = np.std(mat, axis=0, ddof=1) / np.sqrt(len(idx)) if len(idx) > 1 else np.zeros_like(mean_tr)
    ax.fill_between(T_GRID, mean_tr - sem_tr, mean_tr + sem_tr, color=color, alpha=0.18, lw=0)
    ax.plot(T_GRID, mean_tr, color=color, ls=ls, lw=2.1, label=f'{label} (n={len(idx)})')

ax.set_xlim(-200, 800)
ax.set_ylim(-80, 600)
ax.set_xlabel('Time from Target Onset (ms)')
ax.set_ylabel('Goal-Aligned Gaze Displacement Δx (px)')
ax.set_title('Goal-Aligned Saccade Trajectories (Correct Trials)', pad=8)
ax.legend(loc='lower right', handlelength=2.0, labelspacing=0.35)

# -----------------------------------------------------------------------------
# Panel B: Saccadic Reaction Time (SRT) & Gap Effect
# -----------------------------------------------------------------------------
ax = axes[0, 1]
style_ax(ax)
add_panel_label(ax, 'b')

positions = [0.82, 1.18, 1.82, 2.18]
groups_b = [pro_gap, pro_ovl, ant_gap, ant_ovl]
colors_b = [NPG['red'], NPG['navy'], NPG['red'], NPG['navy']]

rng = np.random.default_rng(42)
for pos, vals, col in zip(positions, groups_b, colors_b):
    m = np.mean(vals)
    sd = np.std(vals, ddof=1) if len(vals) > 1 else 0.0
    # Clean semi-transparent bar + SD error bar
    ax.bar(pos, m, width=0.28, color=col, alpha=0.25, edgecolor=col, linewidth=1.3, zorder=2)
    ax.errorbar(pos, m, yerr=sd, fmt='none', ecolor=col, elinewidth=1.4, capsize=4, capthick=1.3, zorder=4)
    # Individual trial jittered points
    jitter = rng.uniform(-0.075, 0.075, size=len(vals))
    ax.scatter(pos + jitter, vals, s=36, color=col, edgecolor='white', linewidth=0.8, alpha=0.95, zorder=5)
    # Mean label
    ax.text(pos, 26, f'{m:.0f} ms', ha='center', va='bottom', fontsize=7.8, fontweight='bold', color=col)

# Gap effect brackets
def add_bracket(ax, x1, x2, y, h, text, color='#222222'):
    ax.plot([x1, x1, x2, x2], [y, y + h, y + h, y], lw=1.0, color=color)
    ax.text((x1 + x2) / 2, y + h + 6, text, ha='center', va='bottom', fontsize=8.0, fontweight='bold', color=color)

_, p_pro = stats.mannwhitneyu(pro_gap, pro_ovl, alternative='two-sided')
_, p_ant = stats.mannwhitneyu(ant_gap, ant_ovl, alternative='two-sided')
add_bracket(ax, 0.82, 1.18, 285, 16, f'Gap effect: +{np.mean(pro_ovl)-np.mean(pro_gap):.0f} ms\n(p = {p_pro:.3f})', NPG['dark'])
add_bracket(ax, 1.82, 2.18, 498, 16, f'Gap effect: +{np.mean(ant_ovl)-np.mean(ant_gap):.0f} ms\n(p = {p_ant:.3f})', NPG['dark'])

ax.set_xticks([1.0, 2.0])
ax.set_xticklabels(['Prosaccade\n(Block 1)', 'Antisaccade\n(Block 2)'], fontweight='bold')
ax.set_xlim(0.45, 2.55)
ax.set_ylim(0, 585)
ax.set_ylabel('Saccadic Reaction Time (ms)')
ax.set_title('Saccadic Reaction Time & Gap Effect (Mean ± SD)', pad=8)

legend_b = [
    mpatches.Patch(facecolor=NPG['red'], edgecolor=NPG['red'], alpha=0.55, label='Gap (200 ms blank)'),
    mpatches.Patch(facecolor=NPG['navy'], edgecolor=NPG['navy'], alpha=0.55, label='Overlap (200 ms overlap)'),
]
ax.legend(handles=legend_b, loc='upper left')

# -----------------------------------------------------------------------------
# Panel C: Trial Outcomes & Directional Accuracy Breakdown
# -----------------------------------------------------------------------------
ax = axes[1, 0]
style_ax(ax)
add_panel_label(ax, 'c')

cond_order = [
    ('Prosaccade', 'Gap', 'Pro · Gap'),
    ('Prosaccade', 'Overlap', 'Pro · Overlap'),
    ('Antisaccade', 'Gap', 'Anti · Gap'),
    ('Antisaccade', 'Overlap', 'Anti · Overlap'),
]
x_c = np.arange(len(cond_order))
pct_corr, pct_scerr, pct_antic = [], [], []
n_corr_list, n_err_list = [], []

for task, paradigm, _ in cond_order:
    sub = trials_df[(trials_df['task']==task) & (trials_df['paradigm']==paradigm)]
    n_tot = len(sub)
    nc = (sub['outcome'] == 'Correct').sum()
    ne = (sub['outcome'] == 'Self-Corrected Error').sum()
    na = (sub['outcome'] == 'Anticipatory / Fixation Break').sum()
    pct_corr.append(nc / n_tot * 100)
    pct_scerr.append(ne / n_tot * 100)
    pct_antic.append(na / n_tot * 100)
    n_corr_list.append(nc)
    n_err_list.append(ne)

pct_corr = np.array(pct_corr)
pct_scerr = np.array(pct_scerr)
pct_antic = np.array(pct_antic)

w_c = 0.56
ax.bar(x_c, pct_corr, width=w_c, color=NPG['teal'], edgecolor='white', lw=0.8, label='Correct First Saccade')
ax.bar(x_c, pct_scerr, width=w_c, bottom=pct_corr, color=NPG['red'], edgecolor='white', lw=0.8, label='Self-Corrected Error')
ax.bar(x_c, pct_antic, width=w_c, bottom=pct_corr + pct_scerr, color=NPG['slate'], edgecolor='white', lw=0.8, label='Anticipatory / Fixation Break')

for xi, pc, pe, pa, nc, ne in zip(x_c, pct_corr, pct_scerr, pct_antic, n_corr_list, n_err_list):
    if pc >= 12:
        ax.text(xi, pc / 2, f'{pc:.1f}%\n({nc}/8)', ha='center', va='center', fontsize=8.0, fontweight='bold', color='white')
    if pe >= 12:
        ax.text(xi, pc + pe / 2, f'{pe:.1f}%\n({ne}/8)', ha='center', va='center', fontsize=8.0, fontweight='bold', color='white')
    if pa >= 12:
        na = 8 - nc - ne
        ax.text(xi, pc + pe + pa / 2, f'{pa:.1f}%\n({na}/8)', ha='center', va='center', fontsize=7.6, fontweight='bold', color='white')

ax.set_xticks(x_c)
ax.set_xticklabels([c[2] for c in cond_order], fontweight='bold')
ax.set_ylim(0, 118)
ax.set_yticks([0, 25, 50, 75, 100])
ax.set_ylabel('Proportion of Trials (%)')
ax.set_title('Trial Outcomes & Gap-Induced Inhibition Errors', pad=8)
ax.legend(loc='upper center', ncol=3, bbox_to_anchor=(0.5, 1.02), columnspacing=0.9, handletextpad=0.4, fontsize=7.6)

# -----------------------------------------------------------------------------
# Panel D: Antisaccade Single-Trial Dynamics (Correct vs Self-Corrected Error)
# -----------------------------------------------------------------------------
ax = axes[1, 1]
style_ax(ax)
add_panel_label(ax, 'd')

ax.axvline(0, color='#222222', ls='--', lw=1.0, zorder=1)
ax.axhline(0, color='#ADB5BD', ls=':', lw=0.9, zorder=1)

anti_corr_idx = trials_df.index[(trials_df['task']=='Antisaccade') & (trials_df['outcome']=='Correct')].values
anti_err_idx = trials_df.index[(trials_df['task']=='Antisaccade') & (trials_df['outcome']=='Self-Corrected Error')].values

for i_row in anti_corr_idx:
    ax.plot(T_GRID, traj_mat[i_row], color=NPG['teal'], alpha=0.28, lw=1.1)
for i_row in anti_err_idx:
    ax.plot(T_GRID, traj_mat[i_row], color=NPG['red'], alpha=0.30, lw=1.1)

mean_ac = np.mean(traj_mat[anti_corr_idx], axis=0)
mean_ae = np.mean(traj_mat[anti_err_idx], axis=0)
ax.plot(T_GRID, mean_ac, color=NPG['teal'], lw=2.5, label=f'Correct Antisaccade (n={len(anti_corr_idx)})')
ax.plot(T_GRID, mean_ae, color=NPG['red'], lw=2.5, label=f'Self-Corrected Error (n={len(anti_err_idx)})')

# Annotate reflexive error dip & voluntary rebound
min_dip_i = np.argmin(mean_ae[(T_GRID >= 100) & (T_GRID <= 400)]) + np.where(T_GRID >= 100)[0][0]
ax.annotate(
    'Reflexive Error Dip\n(toward red dot)',
    xy=(T_GRID[min_dip_i], mean_ae[min_dip_i]),
    xytext=(T_GRID[min_dip_i] + 95, mean_ae[min_dip_i] - 125),
    arrowprops=dict(arrowstyle='->', color=NPG['red'], lw=1.2),
    fontsize=7.8, fontweight='bold', color=NPG['red']
)
ax.annotate(
    '100% Voluntary\nSelf-Correction',
    xy=(450, mean_ae[T_GRID == 450][0]),
    xytext=(480, 175),
    arrowprops=dict(arrowstyle='->', color=NPG['dark'], lw=1.2),
    fontsize=7.8, fontweight='bold', color=NPG['dark']
)

ax.set_xlim(-150, 750)
ax.set_ylim(-480, 680)
ax.set_xlabel('Time from Target Onset (ms)')
ax.set_ylabel('Goal-Aligned Gaze Displacement Δx (px)')
ax.set_title('Antisaccade Dynamics: Correct vs. Self-Corrected Errors', pad=8)
ax.legend(loc='upper left')

fig.suptitle(
    'Participant 001 — Prosaccade & Antisaccade Performance under Gap / Overlap Paradigm (30 Hz Webcam Eye-Tracking)',
    fontsize=11.5, fontweight='bold', y=0.975, color='#111111'
)

fig.savefig('fig1_antisaccade_nature.png', dpi=300)
fig.savefig('fig1_antisaccade_nature.pdf')
plt.close(fig)

# =============================================================================
# 5. Figure 2: Spatial Landing Distribution & Session QC (Nature Style)
# =============================================================================
fig2, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.3), gridspec_kw={'width_ratios': [1.0, 1.35]})
fig2.subplots_adjust(left=0.075, right=0.975, top=0.86, bottom=0.14, wspace=0.26)
fig2.patch.set_facecolor('white')

def plot_cov_ellipse(ax, pts, color, n_std=1.96):
    pts = np.asarray(pts)
    mean = np.mean(pts, axis=0)
    cov = np.cov(pts.T)
    vals, vecs = np.linalg.eigh(cov)
    order = vals.argsort()[::-1]
    vals, vecs = vals[order], vecs[:, order]
    theta = np.degrees(np.arctan2(*vecs[:, 0][::-1]))
    width, height = 2 * n_std * np.sqrt(np.maximum(vals, 1e-6))
    ell = Ellipse(xy=mean, width=width, height=height, angle=theta,
                  facecolor=color, alpha=0.14, edgecolor=color, lw=1.4, ls='--')
    ax.add_patch(ell)

# Panel A: 2D Spatial Distribution of Central Fixation & Left/Right Saccade Landings
style_ax(ax1)
add_panel_label(ax1, 'a')

fix_arr = np.array(fix_points)
left_arr = np.array(land_left_points)
right_arr = np.array(land_right_points)

plot_cov_ellipse(ax1, fix_arr, NPG['navy'])
plot_cov_ellipse(ax1, left_arr, NPG['teal'])
plot_cov_ellipse(ax1, right_arr, NPG['red'])

ax1.scatter(fix_arr[:, 0], fix_arr[:, 1], s=32, color=NPG['navy'], edgecolor='white', lw=0.6, alpha=0.88, label=f'Central Fixation (n={len(fix_arr)})')
ax1.scatter(left_arr[:, 0], left_arr[:, 1], s=38, color=NPG['teal'], edgecolor='white', lw=0.6, alpha=0.9, label=f'Left Goal Landing (n={len(left_arr)})')
ax1.scatter(right_arr[:, 0], right_arr[:, 1], s=38, color=NPG['red'], edgecolor='white', lw=0.6, alpha=0.9, label=f'Right Goal Landing (n={len(right_arr)})')

ax1.invert_yaxis()
ax1.set_xlim(100, 1450)
ax1.set_ylim(780, 150)
ax1.set_xlabel('Horizontal Gaze Position X (px)')
ax1.set_ylabel('Vertical Gaze Position Y (px)')
ax1.set_title('2D Fixation & Saccade Landing Clusters (95% CI)', pad=8)
ax1.legend(loc='lower center', ncol=1, fontsize=7.8)

# Panel B: Full-Session Horizontal Gaze Trace & Block Structure
style_ax(ax2)
add_panel_label(ax2, 'b')

t_sec = (t_all - t_all[0]) / 1000.0
b1_start = (t_all[fix_idxs[0]] - t_all[0]) / 1000.0
b1_end = (t_all[end_idxs[15]] - t_all[0]) / 1000.0
b2_start = (t_all[fix_idxs[16]] - t_all[0]) / 1000.0
b2_end = (t_all[end_idxs[31]] - t_all[0]) / 1000.0

ax2.axvspan(b1_start, b1_end, color=NPG['cyan'], alpha=0.10, label='Block 1: Prosaccade (16 trials)')
ax2.axvspan(b2_start, b2_end, color=NPG['red'], alpha=0.08, label='Block 2: Antisaccade (16 trials)')
ax2.plot(t_sec, x_all, color=NPG['dark'], lw=0.9, alpha=0.9)
ax2.axhline(np.median(fix_arr[:, 0]), color=NPG['navy'], ls=':', lw=1.0, alpha=0.75)

# Mark target onsets on top strip
tgt_sec = (t_all[tgt_idxs] - t_all[0]) / 1000.0
ax2.scatter(tgt_sec, np.full_like(tgt_sec, 1430), marker='v', s=18, color=NPG['red'], alpha=0.8, label='Target Onset Triggers (32/32)')

ax2.set_xlim(0, t_sec[-1])
ax2.set_ylim(130, 1680)
ax2.set_xlabel('Session Elapsed Time (s)')
ax2.set_ylabel('Horizontal Gaze Position X (px)')
ax2.set_title(f'Full-Session Continuous Gaze Trace (2,804 frames, {fps_est:.1f} Hz)', pad=8)
ax2.legend(loc='upper center', ncol=3, fontsize=7.5, columnspacing=0.9, handletextpad=0.4)

fig2.suptitle(
    'Participant 001 — Spatial Calibration Accuracy & Recording Quality Control',
    fontsize=11.5, fontweight='bold', y=0.96, color='#111111'
)

fig2.savefig('fig2_spatial_qc_nature.png', dpi=300)
fig2.savefig('fig2_spatial_qc_nature.pdf')
plt.close(fig2)

print('\nSaved outputs successfully: 001_antisaccade_trial_metrics.csv, fig1_antisaccade_nature.png/.pdf, fig2_spatial_qc_nature.png/.pdf')
