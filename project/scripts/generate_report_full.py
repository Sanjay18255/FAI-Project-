#!/usr/bin/env python3
"""
generate_report_full.py

Generates a more detailed PDF report for the GridWorld project.
Includes:
 - Title page (authors, course, date)
 - Objectives
 - Algorithm descriptions
 - Environment description (GridWorld)
 - Hyperparameters summary (extracted from run-*.csv)
 - Analysis summary (from analysis_summary.csv)
 - Learning curve plots (shaded and plain)
 - Convergence discussion
 - Comparison section

Usage (from `project` folder):
  py -3 -m pip install --user pandas matplotlib pillow
  py -3 scripts\generate_report_full.py -o project/result/grid_report_full.pdf

"""
import os
import glob
import argparse
from datetime import datetime
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

ROOT = os.path.abspath(os.path.dirname(__file__) + os.sep + '..')
RESULT_DIR = os.path.join(ROOT, 'result')
RUN_PATTERN = os.path.join(RESULT_DIR, 'run-*.csv')
ANALYSIS_CSV = os.path.join(RESULT_DIR, 'analysis_summary.csv')
SHAD_PLOTS = sorted(glob.glob(os.path.join(RESULT_DIR, '*shaded*.png')))
PLAIN_PLOTS = sorted(glob.glob(os.path.join(RESULT_DIR, 'avg_reward_*.png')))

parser = argparse.ArgumentParser()
parser.add_argument('-o', '--out', default=os.path.join(RESULT_DIR, 'grid_report_full.pdf'))
parser.add_argument('--authors', default='A VSManoj (23110025); N Eshwar Karthikeya (23110215); O Akash (23110225); M Aniruddh Reddy (23110195)')
parser.add_argument('--course', default='CS329 — Foundations of Artificial Intelligence')
parser.add_argument('--term', default='Fall 2025')
args = parser.parse_args()

# helper to add a text page
def text_page(pdf, title, lines, fontsize=10):
    fig = plt.figure(figsize=(8.27,11.69))
    fig.clf(); ax = fig.add_subplot(111);
    ax.axis('off')
    y = 0.92
    ax.text(0.5, y, title, ha='center', fontsize=16, weight='bold'); y -= 0.06
    for line in lines:
        ax.text(0.06, y, line, ha='left', fontsize=fontsize, wrap=True)
        y -= 0.04
        if y < 0.08:
            pdf.savefig(); plt.close(); fig = plt.figure(figsize=(8.27,11.69)); ax = fig.add_subplot(111); ax.axis('off'); y = 0.92
    pdf.savefig(); plt.close()

# collect run csvs and hyperparameters
run_files = sorted(glob.glob(RUN_PATTERN))
hyperparams = []
runs_info = []
for f in run_files:
    try:
        df = pd.read_csv(f)
        alg = df['algorithm'].iloc[0] if 'algorithm' in df.columns else os.path.basename(f)
        alpha = df['alpha'].iloc[0] if 'alpha' in df.columns else None
        gamma = df['gamma'].iloc[0] if 'gamma' in df.columns else None
        epsilon = df['epsilon'].iloc[0] if 'epsilon' in df.columns else None
        runs_info.append({'file':os.path.basename(f),'algorithm':alg,'alpha':alpha,'gamma':gamma,'epsilon':epsilon,'episodes':int(df['episode'].max())})
        hyperparams.append((alg, alpha, gamma, epsilon))
    except Exception as e:
        print('skip', f, e)

# read analysis summary if exists
analysis_df = None
if os.path.exists(ANALYSIS_CSV):
    analysis_df = pd.read_csv(ANALYSIS_CSV)

# Build report
with PdfPages(args.out) as pdf:
    # Title page
    fig = plt.figure(figsize=(8.27,11.69))
    fig.clf(); ax = fig.add_subplot(111); ax.axis('off')
    ax.text(0.5, 0.75, 'GridWorld — RL Algorithms in Games', ha='center', fontsize=20, weight='bold')
    ax.text(0.5, 0.70, args.course, ha='center', fontsize=12)
    ax.text(0.5, 0.66, args.term, ha='center', fontsize=10)
    ax.text(0.5, 0.60, 'Team / Authors:', ha='center', fontsize=10, weight='bold')
    ax.text(0.5, 0.57, args.authors, ha='center', fontsize=9)
    ax.text(0.5, 0.12, f'Generated on {datetime.now().strftime("%Y-%m-%d %H:%M")}', ha='center', fontsize=8)
    pdf.savefig(); plt.close()

    # Objectives
    text_page(pdf, 'Objectives', [
        '1. Implement Q-Learning, SARSA, and Monte Carlo (first-visit) tabular agents.',
        '2. Provide an interactive GridWorld environment with visualization (policy arrows and value heatmap).',
        '3. Support headless experiments and export per-episode CSVs for analysis.',
        '4. Compare algorithms and compute convergence statistics.',
    ])

    # Algorithms summary
    alg_text = [
        'Implemented algorithms (brief):',
        '',
        'Q-Learning: Off-policy TD control using max_a Q(s\',a\'). Updates Q(s,a) ← Q(s,a) + α [r + γ max_a Q(s\',a\') − Q(s,a)].',
        '',
        'SARSA: On-policy TD control using the action actually taken a\'. Updates Q(s,a) ← Q(s,a) + α [r + γ Q(s\',a\') − Q(s,a)].',
        '',
        'Monte Carlo (First-Visit): Records complete episodes and updates Q(St,At) toward observed returns G using a learning rate α on first visits.',
    ]
    text_page(pdf, 'Algorithms', alg_text)

    # Environment
    env_text = [
        'GridWorld environment used in experiments:',
        '',
        '- Discrete n × n grid; agent moves with actions {Up, Right, Down, Left}.',
        "- Rewards: Goal +10, Step −0.1, Obstacle/Collision −1. Agent stays in place on obstacle or out-of-bounds.",
        '- Episodes terminate on goal or after a maximum step count (default 200).',
        '- The renderer supports policy arrows and a value-function heatmap (V(s)=max_a Q(s,a)).',
    ]
    text_page(pdf, 'Environment — GridWorld', env_text)

    # Hyperparameters summary
    if runs_info:
        lines = ['Detected run files and hyperparameters:','']
        for r in runs_info:
            lines.append(f"{r['file']}: algorithm={r['algorithm']}, episodes={r['episodes']}, alpha={r['alpha']}, gamma={r['gamma']}, epsilon={r['epsilon']}")
        text_page(pdf, 'Run Hyperparameters', lines)
    else:
        text_page(pdf, 'Run Hyperparameters', ['No run CSVs detected in project/result/. Run experiments and export CSVs first.'])

    # Analysis summary table
    if analysis_df is not None:
        # put analysis summary (small table)
        fig = plt.figure(figsize=(8.27,11.69))
        plt.axis('off')
        plt.title('Analysis summary')
        tbl = plt.table(cellText=analysis_df.values, colLabels=analysis_df.columns, loc='center')
        tbl.auto_set_font_size(False); tbl.set_fontsize(8); tbl.scale(1,1.5)
        pdf.savefig(); plt.close()

    # Learning curves: shaded plots if available
    if SHAD_PLOTS:
        for p in SHAD_PLOTS:
            try:
                img = Image.open(p)
                fig = plt.figure(figsize=(8.27, 4))
                plt.imshow(img); plt.axis('off')
                pdf.savefig(); plt.close()
            except Exception as e:
                print('skip plot', p, e)

    # Plain plots
    if PLAIN_PLOTS:
        for p in PLAIN_PLOTS:
            try:
                img = Image.open(p)
                fig = plt.figure(figsize=(8.27, 4))
                plt.imshow(img); plt.axis('off')
                pdf.savefig(); plt.close()
            except Exception as e:
                print('skip plain plot', p, e)

    # Convergence discussion
    conv_lines = [
        'Convergence discussion (automatically computed):',
    ]
    if analysis_df is not None:
        for _, row in analysis_df.iterrows():
            algo = row['algorithm']
            runs = int(row['runs'])
            rc = row.get('mean_convergence_episode', None)
            runs_conv = int(row.get('runs_converged', 0)) if not pd.isna(row.get('runs_converged', None)) else 0
            conv_lines.append(f"- {algo}: runs={runs}, runs_converged={runs_conv}, mean_convergence_episode={rc}")
    else:
        conv_lines.append('No analysis_summary.csv available to compute convergence metrics.')
    text_page(pdf, 'Convergence Discussion', conv_lines)

    # Comparison & notes
    notes = [
        'Comparison notes & limitations:',
        '- Results depend on hyperparameters (α, γ, ε) and environment layout.',
        '- Tabular methods scale poorly to large/continuous state spaces.',
        '- Monte Carlo requires full episodes and is less sample-efficient for sparse rewards.',
        '- TD methods (Q-Learning, SARSA) often learn faster due to bootstrapped updates.',
    ]
    text_page(pdf, 'Comparison & Limitations', notes)

print('Wrote detailed PDF report:', args.out)
