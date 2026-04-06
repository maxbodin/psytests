from io import BytesIO

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt
import numpy as np

from psytests_app.domain.models import ChartRequest


def build_chart_image(payload: ChartRequest) -> bytes:
    """Build a line chart similar to psychometric subtests profile."""
    all_tests = [test.name for section in payload.sections for test in section.tests]
    x_pos = np.arange(len(all_tests))

    figure_width = max(10, len(all_tests) * 1.1)
    fig, ax = plt.subplots(figsize=(figure_width, 6.5))

    start = 0
    for section in payload.sections:
        section_scores = [test.score for test in section.tests]
        series = [None] * start + section_scores + [None] * (len(all_tests) - start - len(section.tests))
        ax.plot(x_pos, series, 'o-', color='#1f2937', markersize=6, linewidth=2)
        start += len(section.tests)

    ax.set_title(payload.title, fontsize=14, fontweight='bold')
    ax.set_xticks(x_pos)
    ax.set_xticklabels(all_tests)

    ax.set_ylim(payload.min_score, payload.max_score)
    ax.set_yticks(np.arange(payload.min_score, payload.max_score + 1, 1))
    ax.grid(True, alpha=0.3, linestyle='--')

    running = 0
    for section in payload.sections[:-1]:
        running += len(section.tests)
        ax.axvline(x=running - 0.5, color='gray', linestyle=':', alpha=0.5)

    section_title_y = payload.max_score - 1
    start = 0
    for section in payload.sections:
        center_x = start + (len(section.tests) - 1) / 2
        ax.text(
            center_x,
            section_title_y,
            section.name,
            ha='center',
            va='bottom',
            fontsize=10,
            fontweight='bold',
            color='#111827',
        )
        start += len(section.tests)

    fig.tight_layout()
    image_stream = BytesIO()
    fig.savefig(image_stream, format='png', dpi=140)
    plt.close(fig)

    image_stream.seek(0)
    return image_stream.getvalue()

