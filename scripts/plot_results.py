"""Rebuild the results chart from frozen metrics; no model execution.

Run after `run_project.py report` to apply the final chart styling.
"""
import csv
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '.cache/matplotlib')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    with Path('results/metrics.csv').open(newline='') as f:
        metrics = {r['method']: r for r in csv.DictReader(f)}
    with Path('results/figure_values.csv').open(newline='') as f:
        recorded = {(r['method'], r['metric']): float(r['percent']) for r in csv.DictReader(f)}
    plt.rcParams.update({
        'font.family': 'DejaVu Sans', 'font.size': 14,
        'text.color': '#263743', 'axes.labelcolor': '#52616B',
        'xtick.color': '#263743', 'ytick.color': '#71808A',
        'svg.fonttype': 'none',
    })
    fig, ax = plt.subplots(figsize=(10, 6), facecolor='white')
    x = np.arange(3)
    labels = ['Hit@1', 'Hit@3', 'Hit@5']
    for j, (method, name, color) in enumerate([
        ('keyword', 'Keyword', '#91A5B5'),
        ('semantic', 'Semantic (MiniLM)', '#167D8D'),
    ]):
        values = [100 * float(metrics[method][f'hit_at_{k}']) for k in (1, 3, 5)]
        for label, value in zip(labels, values):
            assert abs(value - recorded[(method, label)]) < 1e-10
        bars = ax.bar(x + (j - .5) * .32, values, width=.28,
                      color=color, edgecolor='none', label=name, zorder=3)
        ax.bar_label(bars, labels=[f'{v:.1f}%' for v in values],
                     padding=8, fontsize=16, color='#263743')
    ax.set_xticks(x, labels, fontsize=16)
    ax.set_ylim(0, 100)
    ax.set_xlim(-.55, 2.55)
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_ylabel('Claims with evidence retrieved (%)', fontsize=13, labelpad=14)
    ax.tick_params(axis='both', length=0, pad=10)
    ax.yaxis.grid(True, color='#E9EEF1', linewidth=.8, zorder=0)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.legend(loc='lower center', bbox_to_anchor=(.5, 1.075), ncol=2,
              frameon=False, fontsize=14, handlelength=1.15,
              handleheight=.9, columnspacing=2.2)
    fig.subplots_adjust(left=.12, right=.98, bottom=.12, top=.81)
    # Fixed full-size export preserves the 3000 x 1800 figure dimensions.
    fig.savefig('results/retrieval_comparison.png', dpi=300, facecolor='white')
    fig.savefig('results/retrieval_comparison.svg', facecolor='white')
    plt.close(fig)
    print('Minimal PNG and SVG exported; all six values match the original results.')


if __name__ == '__main__':
    main()
