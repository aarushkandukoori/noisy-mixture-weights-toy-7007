'''Entry point. Run from the repo root with: python3 src/run_demo.py

Toy illustration on synthetic data. Nothing is trained here.

Question: if a target is split among several samplers and then rebuilt by
weighting each one with its partition function Z, how much do errors in the
log Z estimates matter, and does overlap between the regions change that?

Inspired by Younis et al., Mixture of GFlowNets (arXiv:2610.17007).
The grid, the fixed partition, the noise model and all settings are choices
made for this toy. They are not taken from the paper.

The calculation uses only the standard library. The figure uses matplotlib
when it is available, and a small built-in plotter when it is not.
'''

import json
import os
import random

from toy_figure import draw_figure
from toy_partition import N_MODES, ToyMixture, evaluate, make_target

TARGET_SEED = 0
NOISE_SEED = 1
N_DRAWS = 200            # random sets of log Z errors per setting
ERROR_SDS = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0]
FIXED_SD = 0.5           # error size used when the overlap is swept
WIDTHS = [1, 2, 3, 4, 5, 6, 8, 12, 20]   # overlap widths, in grid cells
NAMED = {'narrow': 1, 'medium': 4, 'wide': 8}


def ticks(top, step):
    '''Evenly spaced axis ticks from 0 up to top.'''
    return [round(i * step, 4) for i in range(int(top / step) + 1)]


def build_panels(error_sweep, overlap_sweep):
    '''Describe both panels in a plain form that either plotter can draw.'''
    styles = {'narrow': ('s', '-'), 'medium': ('o', '--'), 'wide': ('^', ':')}
    series = []
    for name, width in NAMED.items():
        marker, dash = styles[name]
        series.append({
            'label': 'overlap width %d' % width,
            'x': ERROR_SDS,
            'y': [row['tv'] for row in error_sweep[name]],
            'line_y': [row['formula'] for row in error_sweep[name]],
            'marker': marker,
            'dash': dash,
        })
    top_a = 1.1 * max(max(s['y'] + s['line_y']) for s in series)
    panel_a = {
        'title': 'markers: simulated, lines: formula',
        'xlabel': 'log Z error (std. dev.)',
        'ylabel': 'total variation distance',
        'xlim': (-0.04, 1.06), 'ylim': (0.0, top_a),
        'xticks': [0.0, 0.25, 0.5, 0.75, 1.0], 'yticks': ticks(top_a, 0.1),
        'series': series, 'notes': [],
    }

    xs = [row['modes'] for row in overlap_sweep]
    ys = [row['tv'] for row in overlap_sweep]
    top_b = 1.2 * max(ys)
    panel_b = {
        'title': 'one point per overlap width',
        'xlabel': 'modes per member (effective)',
        'ylabel': 'distance at error sd %.1f' % FIXED_SD,
        'xlim': (0.0, N_MODES + 1.0), 'ylim': (0.0, top_b),
        'xticks': [1, 4, 8, 12, 16], 'yticks': ticks(top_b, 0.05),
        'series': [{'label': None, 'x': xs, 'y': ys, 'line_y': ys,
                    'marker': 's', 'dash': '-'}],
        'notes': [(row['modes'], row['tv'], 'width %d' % row['width'])
                  for row in overlap_sweep if row['width'] in NAMED.values()],
    }
    return [panel_a, panel_b]


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, 'results')
    os.makedirs(out_dir, exist_ok=True)

    target = make_target(TARGET_SEED)
    mixtures = {width: ToyMixture(target, width) for width in WIDTHS}

    # The same standard normal draws are reused in every setting, so that
    # differences between settings do not come from different noise.
    rng = random.Random(NOISE_SEED)
    draws = [[rng.gauss(0.0, 1.0) for _ in range(N_MODES)]
             for _ in range(N_DRAWS)]

    # Check: with exact log Z values every mixture should equal the target.
    no_error = [0.0] * N_MODES
    exact_gap = max(mix.compare(no_error)[0] for mix in mixtures.values())

    # Sweep 1: grow the log Z error at three fixed overlap widths.
    error_sweep = {}
    for name, width in NAMED.items():
        rows = []
        for sd in ERROR_SDS:
            tv, lowest = evaluate(mixtures[width], sd, draws)
            rows.append({'tv': tv, 'lowest': lowest,
                         'formula': mixtures[width].first_order_tv(sd)})
        error_sweep[name] = rows

    # Sweep 2: keep the error size fixed and change the overlap width.
    overlap_sweep = []
    for width in WIDTHS:
        tv, lowest = evaluate(mixtures[width], FIXED_SD, draws)
        overlap_sweep.append({
            'width': width, 'tv': tv, 'lowest': lowest,
            'formula': mixtures[width].first_order_tv(FIXED_SD),
            'modes': mixtures[width].modes_per_member()})
    by_width = {row['width']: row for row in overlap_sweep}

    results = {
        'members': N_MODES,
        'error_draws': N_DRAWS,
        'log_z_error_sd': FIXED_SD,
        'tv_with_exact_log_z': float('%.2e' % exact_gap),
    }
    for name, width in NAMED.items():
        results['tv_%s' % name] = round(by_width[width]['tv'], 4)
    for name, width in NAMED.items():
        results['modes_per_member_%s' % name] = round(
            by_width[width]['modes'], 2)
    for name in ('narrow', 'wide'):
        results['lowest_mode_ratio_%s' % name] = round(
            by_width[NAMED[name]]['lowest'], 3)
    with open(os.path.join(out_dir, 'results.json'), 'w') as handle:
        json.dump(results, handle, indent=2)

    plotter = draw_figure(
        os.path.join(out_dir, 'figure.png'),
        'Toy mixture with noisy log Z weights (synthetic data)',
        build_panels(error_sweep, overlap_sweep))

    print('Toy illustration on synthetic data (%d modes, %d members)'
          % (N_MODES, N_MODES))
    print('Largest distance to target with exact log Z: %.1e' % exact_gap)
    print('With log Z error sd %.1f, averaged over %d draws:'
          % (FIXED_SD, N_DRAWS))
    print('  width  distance  formula  modes/member  lowest mode ratio')
    for row in overlap_sweep:
        print('  %5d  %8.4f  %7.4f  %12.2f  %17.3f' % (
            row['width'], row['tv'], row['formula'], row['modes'],
            row['lowest']))
    print('Lowest mode ratio is the mixture mass over the target mass, for')
    print('the mode that loses the most in each draw (1 means no loss).')
    print('Figure drawn with %s.' % plotter)
    print('Wrote results/results.json and results/figure.png')


if __name__ == '__main__':
    main()
