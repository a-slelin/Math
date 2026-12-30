"""
Тройной узел и резонанс 1:3 для варианта 17.

    python node.py [A]            # ищем узел при заданном A
    python node.py --resonance    # подбираем ещё и A
"""

import argparse
import itertools
import sys

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import MaxNLocator

from const import A, EPS_MIN, RESULTS_DIR, TAU_2
from equation import characteristic, characteristic_derivative, crossing_direction, d_curve
from partition import count_unstable_roots, DELTA_ZERO_STEP
from triple import BRANCH_COLORS, KNOWN_GUESSES, count_in_halfplane, newton

PAIRS = tuple(itertools.combinations(range(3), 2))
# Начальные приближения (a₁, a₂, ε, A, ω₁, ω₂, ω₃) для двух резонансов.
# Индекс j задаёт условие ω[j] = 3ω[0]. Частоты уточняются вместе с параметрами.
RESONANCES = {
    1: (0, 1, 0.2, 1.3, 0.5, 1.5, 2.5),
    2: (0.7, -0.5, 0.4, 0.2, 1.2, 1.8, 3.6),
}


def equations(point, eps, A, omega):
    """По два вещественных уравнения на каждую частоту. Деления на sin(4ω) нет."""
    p = characteristic(1j * omega, *point, eps, A)
    return np.r_[p.real, p.imag]


def refine(guess, func):
    """Сходимость проверяем по невязке, в том числе при выходе по числу шагов."""
    try:
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            x = newton(guess, steps=25, tol=1e-13, func=func)
            if np.all(np.isfinite(x)) and np.max(abs(func(x))) < 1e-10:
                return x
    except (FloatingPointError, np.linalg.LinAlgError):
        pass
    raise ValueError('Не удалось уточнить пересечение методом Ньютона.')


def check_node(point, eps, A, w):
    """Проверяем простоту трёх пар, спектральный зазор и переход D₀ → D₆."""
    if not (EPS_MIN <= eps <= 1 and w[0] > 0 and np.all(np.diff(w) > 1e-6)):
        raise ValueError('Нужны три различные положительные частоты и допустимое ε.')
    dp = characteristic_derivative(1j * w, *point, eps, A)
    if min(abs(dp)) < 1e-7 or min(abs(np.sin(4 * w))) < 1e-7:
        raise ValueError('Вырожденная точка. Нужен отдельный анализ ветвей.')

    # Радиус с запасом: за ним ε²|λ|² больше суммы модулей остальных членов P.
    shift = 0.001
    radius = (abs(A) + np.sqrt(1 + sum(abs(point)) * np.exp(TAU_2 * shift)) + 1) / eps
    counts = [count_in_halfplane(*point, eps, s, radius, 200_001, A) for s in (shift, -shift)]
    if not np.allclose(counts, [0, 6], atol=1e-6):
        raise ValueError('Не подтверждено отделение трёх пар от остального спектра.')

    # Выбираем направление, в котором все три Re λ растут, вдали от касательных.
    gradients = np.array(crossing_direction(w, *point, eps, A)).T
    angles = np.linspace(0, 2 * np.pi, 720, endpoint=False)
    directions = np.array([np.cos(angles), np.sin(angles)])
    speeds = (gradients @ directions).min(axis=0)
    if speeds.max() <= 0:
        raise ValueError('Нет общего направления перехода в D₆.')
    direction = directions[:, speeds.argmax()]
    for distance in (0.002, 0.001):
        sides = point[:, None] + distance * direction[:, None] * np.array([-1, 1])
        n = count_unstable_roots(eps, A, *sides, step=distance / 10)
        if list(n) != [0, 6]:
            raise ValueError('Переход D₀ → D₆ не подтверждён.')
    return direction


def find_node(A=A, resonance=None):
    """При заданном A решаем 6 уравнений, в резонансе добавляем седьмое и ищем A."""
    if resonance is not None:
        def resonant(x):
            p = equations(x[:2], x[2], x[3], x[4:])
            return np.r_[p, x[4 + resonance] - 3 * x[4]]

        x = refine(RESONANCES[resonance], resonant)
        point, eps, A, w = x[:2], x[2], x[3], x[4:]
        return point, eps, A, w, check_node(point, eps, A, w)

    if not np.isfinite(A):
        raise ValueError('A должно быть конечным.')
    # Продолжаем известные узлы из A = 1 небольшими шагами. Симметричное
    # решение с двумя совпавшими частотами тройным узлом не считается.
    for guess in KNOWN_GUESSES:
        *w, eps = newton(guess)
        x = np.r_[d_curve(w[0], eps, 1), eps, w]
        try:
            for a in np.linspace(1, A, 2 + int(min(abs(A - 1), 2.5) / 0.025))[1:]:
                x = refine(x, lambda y: equations(y[:2], y[2], a, y[3:]))
            point, eps, w = x[:2], x[2], x[3:]
            return point, eps, A, w, check_node(point, eps, A, w)
        except ValueError:
            continue
    raise ValueError(f'При A = {A:g} из известных приближений узел с переходом D₀ → D₆ не найден.')


def pair_intersections(point, eps, A, w):
    """Сечение при соседнем ε: уточняем координаты и обе частоты каждого пересечения."""
    pairs = []
    for i, j in PAIRS:
        x = refine([*point, w[i], w[j]], lambda y: equations(y[:2], eps, A, y[2:]))
        if x[2] <= 0 or x[3] - x[2] < 1e-6 or np.max(abs(x[2:] - w[[i, j]])) > 0.1:
            raise ValueError('При уточнении потеряна одна из двух ветвей.')
        pairs.append(x)
    return np.array(pairs)


def plot_node(A=A, resonance=None):
    """Показываем, как три попарных пересечения сливаются в одно."""
    point, eps, A, w, direction = find_node(A, resonance)
    nearby = eps + (0.002 if eps <= 0.998 else -0.002)
    pairs = pair_intersections(point, nearby, A, w)
    ratios = [w[j] / w[i] for i, j in PAIRS]
    names = ('ω₁', 'ω₂', 'ω₃')
    title = 'Тройной узел' if resonance is None else f'Резонанс 1:3   ({names[resonance]} = 3ω₁)'
    print(f'{title}, A = {A:.10f}, ε* = {eps:.10f}, (a₁, a₂) = ({point[0]:.10f}, {point[1]:.10f})')
    print('  ω₁, ω₂, ω₃ = ' + ', '.join(f'{v:.10f}' for v in w))
    print(f'  ω₂/ω₁ = {ratios[0]:.8f}, ω₃/ω₁ = {ratios[1]:.8f}, ω₃/ω₂ = {ratios[2]:.8f}')
    print(f'  max |P(iω)| = {max(abs(characteristic(1j * w, *point, eps, A))):.2e}')
    print(f'  Re λ > 0.001: 0 корней, Re λ > −0.001: 6 корней. Направление D₀ → D₆: {direction}')
    if resonance is not None:
        print(f'  |{names[resonance]} − 3ω₁| = {abs(w[resonance] - 3 * w[0]):.2e}')
    for (i, j), (a1, a2, u, v) in zip(PAIRS, pairs):
        print(f'  ε = {nearby:.10f}, ветви {i + 1} и {j + 1}: ({a1:.9f}, {a2:.9f}), ω = {u:.9f}, {v:.9f}')

    fig, axes = plt.subplots(1, 2, figsize=(11, 6))
    fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.21, wspace=0.30)
    for ax, e, dots in zip(axes, (nearby, eps), (pairs[:, :2], point[None, :])):
        for idx, (freq, color) in enumerate(zip(w, BRANCH_COLORS), 1):
            # Сгущаем точки к частоте узла, не соединяем ветви через полюс.
            k = int(freq // DELTA_ZERO_STEP)
            offset = np.linspace(-1, 1, 12001) ** 3 * DELTA_ZERO_STEP
            t = freq + offset
            t = t[(t > k * DELTA_ZERO_STEP) & (t < (k + 1) * DELTA_ZERO_STEP)]
            ax.plot(*d_curve(t, e, A), lw=2, color=color, label=f'{names[idx - 1]} ≈ {freq:.6f}')
        center = dots.mean(axis=0)
        width = 1.45 * np.max(abs(dots - center)) if e != eps else 0.003
        ax.scatter(*dots.T, s=48, facecolor='white', edgecolor='#222222', zorder=5)
        ax.set(xlim=(center[0] - width, center[0] + width), ylim=(center[1] - width, center[1] + width),
               xlabel='a₁', ylabel='a₂', title=f'ε = {e:.9f}' + ('  (узел)' if e == eps else ''))
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.yaxis.set_major_locator(MaxNLocator(6))
        ax.ticklabel_format(useOffset=False)
        ax.grid(True, alpha=0.25)
    for sign, label in ((-1, 'N = 0'), (1, 'N = 6')):
        pos = point + sign * 0.002 * direction
        axes[1].text(*pos, label, ha='center', va='center', fontsize=12, bbox=dict(fc='white', ec='none'))
    fig.suptitle(f'Вариант 17. {title},  A = {A:.9f}\n(a₁*, a₂*) = ({point[0]:.9f}, {point[1]:.9f})', fontsize=14)
    fig.legend(*axes[1].get_legend_handles_labels(), loc='lower center', bbox_to_anchor=(0.5, 0.067),
               ncol=3, frameon=False)
    fig.text(0.5, 0.045, f'ω₂/ω₁ = {ratios[0]:.6f}      ω₃/ω₁ = {ratios[1]:.6f}      ω₃/ω₂ = {ratios[2]:.6f}',
             ha='center', fontsize=11)
    RESULTS_DIR.mkdir(exist_ok=True)
    name = f'node_A={A:g}' if resonance is None else f'resonance_1_{resonance + 1}'
    fig.savefig(RESULTS_DIR / f'{name}.png', dpi=140)
    return fig


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('A', nargs='?', type=float, help='заданное A (по умолчанию 1)')
    parser.add_argument('--resonance', action='store_true', help='подобрать A для двух резонансов 1:3')
    args = parser.parse_args()
    if args.resonance and args.A is not None:
        parser.error('При поиске резонанса A подбирается. Уберите заданное значение A.')
    try:
        if args.resonance:
            for j in RESONANCES:
                plot_node(resonance=j)
        else:
            plot_node(A if args.A is None else args.A)
    except ValueError as exc:
        parser.error(str(exc))
    plt.show()


if __name__ == '__main__':
    main()
