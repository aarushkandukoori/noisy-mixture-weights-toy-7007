'''Draw the two-panel figure for the toy illustration on synthetic data.

Uses matplotlib when it can be imported. If it cannot, the same panels are
drawn by the small plotter in plain_plot.py, so the demo still finishes.
'''

import plain_plot


def draw_figure(path, title, panels):
    '''Save the figure and return the name of the plotter that drew it.'''
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except Exception:   # missing, or present but broken
        plain_plot.draw(path, title, panels)
        return 'the built-in plotter (matplotlib was not available)'

    fig, axes = plt.subplots(1, 2, figsize=(7.5, 4.2), dpi=120)
    for axis, panel in zip(axes, panels):
        for item in panel['series']:
            axis.plot(item['x'], item['line_y'], color='black',
                      linewidth=1.0, linestyle=item['dash'])
            axis.plot(item['x'], item['y'], color='black', linestyle='none',
                      marker=item['marker'], markersize=5,
                      markerfacecolor='black' if item['marker'] == 's'
                      else 'white', label=item['label'])
        for x, y, text in panel['notes']:
            axis.annotate(text, (x, y), xytext=(6, 5),
                          textcoords='offset points', fontsize=8)
        axis.set_xlim(*panel['xlim'])
        axis.set_ylim(*panel['ylim'])
        axis.set_xticks(panel['xticks'])
        axis.set_yticks(panel['yticks'])
        axis.set_xlabel(panel['xlabel'], fontsize=9)
        axis.set_ylabel(panel['ylabel'], fontsize=9)
        axis.set_title(panel['title'], fontsize=9)
        axis.tick_params(labelsize=8)
        if any(item['label'] for item in panel['series']):
            axis.legend(fontsize=8, frameon=False, loc='upper left')
    fig.suptitle(title, fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=120)
    plt.close(fig)
    return 'matplotlib'
