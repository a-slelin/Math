"""
Отрисовка графиков (matplotlib):
  * plot_partition     — главный график D-разбиения при фиксированных ε и A;
  * plot_eps_evolution — сравнение областей устойчивости для нескольких ε.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib import patheffects
from matplotlib.colors import ListedColormap, BoundaryNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from const import TAU_1, TAU_2
from equation import zero_root_line, guaranteed_radius
from partition import connected_regions, deepest_point

# Палитра: зелёный — область устойчивости (N = 0), дальше — тёплые тона,
# которые темнеют с ростом N (при N ≥ 8 цвет больше не меняется)
STABLE_COLOR = '#7fc97f'
UNSTABLE_COLORS = ('#fdf1d6', '#fddbaa', '#fcbf80', '#f99d5e', '#ef7548', '#dc4f3a', '#bf2f32', '#97182e')

# Цвета линий: D-кривая, прямая λ = 0, особые прямые, ромб гарантированной устойчивости
CURVE_COLOR = '#1f3b73'
ZERO_LINE_COLOR = '#b5179e'
SINGULAR_COLOR = '#555555'
RHOMB_COLOR = '#111111'

# Штриховка: расстояние между штрихами (в точках) и их длина
TICK_SPACING = 7
TICK_LENGTH = 0.6

# Уравнение для заголовков (в синтаксисе mathtext)
TITLE = r'$\varepsilon^2\lambda^2 + \varepsilon A\lambda + 1 + a_1 e^{-2\lambda} + a_2 e^{-6\lambda} = 0$'


def roots_colormap(n_max):
    """
    Дискретная палитра для N = 0, 1, ..., n_max: каждому целому N — свой цвет.
    BoundaryNorm с границами -0.5, 0.5, 1.5, ... ставит целое N точно в «свою» клетку палитры.
    """
    colors = [STABLE_COLOR] + [UNSTABLE_COLORS[min(i, len(UNSTABLE_COLORS) - 1)] for i in range(n_max)]
    return ListedColormap(colors), BoundaryNorm(np.arange(-0.5, n_max + 1.5), n_max + 1)


def draw_boundaries(ax, branches, lines, a1_lim, eps, A, ticks=True):
    """
    D-кривые (со штриховкой), прямая λ = 0 и особые прямые.

    Штрихи рисует withTickedStroke: angle = 90 — штрихи слева по ходу линии, angle = -90 — справа.
    Поэтому для ветви берём angle = 90·side, где side посчитан в partition.hatch_side.
    """
    for b in branches:
        effects = [patheffects.withTickedStroke(angle=90 * b['side'], spacing=TICK_SPACING, length=TICK_LENGTH)] \
            if ticks else None
        ax.plot(b['a1'], b['a2'], color=CURVE_COLOR, lw=1.6, path_effects=effects)

    # На прямой λ = 0 знак P′(0) = εA + 6 + 4a₁ меняется в точке кратного корня.
    # При движении слева направо угол +90° даёт штрихи вверх, −90° — вниз.
    a1 = np.array(a1_lim)
    if ticks:
        pivot = -(eps * A + TAU_2) / (TAU_2 - TAU_1)
        for start, stop, angle in ((a1[0], min(pivot, a1[1]), 90), (max(pivot, a1[0]), a1[1], -90)):
            if start < stop:
                x = np.array([start, stop])
                effects = [patheffects.withTickedStroke(angle=angle, spacing=TICK_SPACING, length=TICK_LENGTH)]
                ax.plot(x, zero_root_line(x), color=ZERO_LINE_COLOR, lw=1.8, path_effects=effects)
    else:
        ax.plot(a1, zero_root_line(a1), color=ZERO_LINE_COLOR, lw=1.8)

    # Особая прямая c₁·a₁ + c₂·a₂ = c, выраженная через a₂ (c₂ = ±1, на ноль не делим)
    for c1, c2, c in lines:
        ax.plot(a1, (c - c1 * a1) / c2, color=SINGULAR_COLOR, lw=1.4, ls='--')


def draw_rhomb(ax, A):
    """Ромб |a₁| + |a₂| = m(A) — гарантированная устойчивость при любом ε > 0."""
    m = guaranteed_radius(A)
    if m > 0:  # при A ≤ 0 ромб вырождается в точку — не рисуем
        # Обходим вершины (m, 0) → (0, m) → (-m, 0) → (0, -m) и возвращаемся в начало
        ax.plot([m, 0, -m, 0, m], [0, m, 0, -m, 0], color=RHOMB_COLOR, lw=1.2, ls=(0, (4, 3)))


def setup_axes(ax, a1_lim, a2_lim):
    """Общее оформление осей: окно, одинаковый масштаб по осям, оси координат, подписи, сетка."""
    ax.set_xlim(a1_lim)
    ax.set_ylim(a2_lim)
    ax.set_aspect('equal')
    ax.axhline(0, color='k', lw=0.5, alpha=0.4)
    ax.axvline(0, color='k', lw=0.5, alpha=0.4)
    ax.set_xlabel(r'$a_1$', fontsize=13)
    ax.set_ylabel(r'$a_2$', fontsize=13)
    ax.grid(True, alpha=0.25)


def label_regions(ax, roots, a1, a2, min_share=0.004):
    """
    Подписываем число неустойчивых корней N в каждой достаточно крупной области.
    Область устойчивости (N = 0) подписываем, даже если она маленькая.
    """
    for value, mask in connected_regions(roots):
        # Совсем мелкие кусочки (узкие полоски вдоль кривых) не подписываем, чтобы не засорять график
        min_size = 4 if value == 0 else min_share * roots.size
        if mask.sum() < min_size:
            continue
        # Подпись ставим в самую «глубокую» точку области — там она точно не налезет на границу
        i, j = deepest_point(mask)
        ax.text(a1[j], a2[i], f'{value}', ha='center', va='center', fontsize=12, fontweight='bold',
                color='#1b5e20' if value == 0 else '#3b1d0f',
                bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='none', alpha=0.75))


def plot_partition(eps, A, a1, a2, roots, branches, lines, a1_lim, a2_lim, path):
    """Главный график: D-разбиение плоскости (a₁, a₂) при фиксированных ε и A."""
    fig, ax = plt.subplots(figsize=(10, 9))

    # Фон: карта N по сетке. origin='lower' — строка 0 массива внизу (a₂ растёт вверх),
    # extent растягивает картинку на реальные координаты окна.
    n_max = int(roots.max())
    cmap, norm = roots_colormap(n_max)
    extent = (a1[0], a1[-1], a2[0], a2[-1])
    ax.imshow(roots, origin='lower', extent=extent, cmap=cmap, norm=norm, interpolation='nearest', alpha=0.9)

    # Поверх фона — границы со штриховкой, ромб и подписи N
    draw_boundaries(ax, branches, lines, a1_lim, eps, A)
    draw_rhomb(ax, A)
    label_regions(ax, roots, a1, a2)
    setup_axes(ax, a1_lim, a2_lim)

    # Легенду собираем вручную: imshow и штрихованные линии сами в неё не попадают.
    # Ромб и особые прямые добавляем, только если они есть на графике.
    legend = [
        Patch(fc=STABLE_COLOR, label='Область устойчивости (N = 0)'),
        Patch(fc=UNSTABLE_COLORS[2], label='Неустойчивость (N > 0)'),
        Line2D([], [], color=CURVE_COLOR, lw=1.6, label=r'$\lambda = \pm i\omega$ (D-кривая)'),
        Line2D([], [], color=ZERO_LINE_COLOR, lw=1.8, label=r'$\lambda = 0$: $1 + a_1 + a_2 = 0$'),
    ]
    if guaranteed_radius(A) > 0:
        legend.append(Line2D([], [], color=RHOMB_COLOR, lw=1.2, ls=(0, (4, 3)),
                             label=rf'$|a_1| + |a_2| < m(A) = {guaranteed_radius(A):.3f}$ (любое ε)'))
    if lines:
        legend.append(Line2D([], [], color=SINGULAR_COLOR, lw=1.4, ls='--', label='Особые прямые (sin 4ω = 0)'))
    ax.legend(handles=legend, loc='upper right', fontsize=9.5, framealpha=0.95)
    ax.set_title(f'D-разбиение: {TITLE}\n' + rf'$\varepsilon = {eps:g},\ A = {A:g}$'
                 + '   (числа — количество корней с Re λ > 0)', fontsize=12)

    fig.tight_layout()
    fig.savefig(path, dpi=150)
    return fig


def plot_eps_evolution(A, a1, a2, panels, a1_lim, a2_lim, path):
    """
    Сравнение областей устойчивости для разных ε.
    panels — список (ε, маска устойчивости, ветви D-кривой, особые прямые).
    """
    # Раскладываем панели по сетке в 3 столбца
    cols = 3
    rows = int(np.ceil(len(panels) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 5 * rows))
    extent = (a1[0], a1[-1], a2[0], a2[-1])
    stable_cmap = ListedColormap(['white', STABLE_COLOR])  # False — белый, True — зелёный

    # На маленьких панелях штриховку не рисуем — она бы слилась в сплошную полосу
    for ax, (eps, stable, branches, lines) in zip(axes.flat, panels):
        ax.imshow(stable, origin='lower', extent=extent, cmap=stable_cmap, vmin=0, vmax=1,
                  interpolation='nearest', alpha=0.9)
        draw_boundaries(ax, branches, lines, a1_lim, eps, A, ticks=False)
        draw_rhomb(ax, A)
        setup_axes(ax, a1_lim, a2_lim)
        title = rf'$\varepsilon = {eps:g}$' + ('  (предельный случай)' if eps == 0 else '')
        ax.set_title(title, fontsize=13)

    # Лишние клетки сетки (если панелей не кратно 3) прячем
    for ax in axes.flat[len(panels):]:
        ax.set_visible(False)

    fig.suptitle(f'Эволюция области устойчивости по ε,  A = {A:g}\n{TITLE}', fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    return fig
