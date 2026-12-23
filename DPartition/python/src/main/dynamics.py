"""
Численное решение нелинейного уравнения с двумя запаздываниями (вариант 17).
На отрезке [−6, 0] задаём историю x(t) = B cos(ωt), поэтому x′(0) = 0.
"""

import matplotlib.pyplot as plt
import numpy as np

from const import RESULTS_DIR, TAU_1, TAU_2


def integrate(eps, A, a1, a2, omega, amplitude, step, duration, method):
    """Метод шагов. Запаздывания должны содержать целое число шагов сетки."""
    if method not in ('euler', 'heun'):
        raise ValueError('Выберите метод Эйлера или Хойна.')
    if not np.all(np.isfinite([eps, A, a1, a2, omega, amplitude, step, duration])) or eps <= 0:
        raise ValueError('Требуются конечные параметры и ε > 0.')
    if not 1e-5 <= step <= min(TAU_1, TAU_2) or not step <= duration <= 5_000_000 * step:
        raise ValueError('Нужны 0.00001 ≤ h ≤ 2 и от 1 до 5 000 000 шагов по времени.')
    if abs(amplitude) > 1e6:
        raise ValueError('Уменьшите амплитуду истории.')
    n1, n2, steps = (round(t / step) for t in (TAU_1, TAU_2, duration))
    if not np.allclose([n1 * step, n2 * step, steps * step], [TAU_1, TAU_2, duration], rtol=0, atol=1e-9):
        raise ValueError('Задержки 2, 6 и время расчёта должны делиться на h без остатка.')

    def acceleration(u, v, k):
        # На обоих этапах Хойна x(t−2) и x(t−6) уже известны.
        y, z = x[k - n1], x[k - n2]
        return (u ** 3 + y ** 3 + z ** 3 - eps * A * v - u - a1 * y - a2 * z) / eps ** 2

    time = np.arange(steps + 1) * step
    x = np.empty(n2 + steps + 1)
    x[:n2 + 1] = amplitude * np.cos(omega * np.arange(-n2, 1) * step)
    velocity = np.empty(steps + 1)
    velocity[0] = 0
    for i in range(steps):
        k = n2 + i
        u, v = x[k], velocity[i]
        f = acceleration(u, v, k)
        u1, v1 = u + step * v, v + step * f
        if method == 'heun':
            g = acceleration(u1, v1, k + 1)
            u1, v1 = u + step * (v + v1) / 2, v + step * (f + g) / 2
        if not np.isfinite(u1 + v1) or max(abs(u1), abs(v1)) > 1e6:
            raise ValueError(f'Рост решения при t ≈ {time[i + 1]:g}. Уменьшите h, время или амплитуду истории.')
        x[k + 1], velocity[i + 1] = u1, v1
    return time, x[n2:], velocity


def plot_dynamics(eps, A, omega, mu, data, amplitude=0.04, step=0.005, duration=120):
    """Сравниваем методы в одной точке плоскости и при одной начальной истории."""
    a1, a2 = np.array([data['a1'], data['a2']]) + mu * data['normal']
    curves = []
    for method, name, color in (('euler', 'Эйлер', '#eb6834'), ('heun', 'Хойн', '#1f3b73')):
        t, x, v = integrate(eps, A, a1, a2, omega, amplitude, step, duration, method)
        curves.append((name, color, x, v))
        print(f'  {name}, h = {step:g}: x({duration:g}) = {x[-1]:.8f}, x′({duration:g}) = {v[-1]:.8f}')

    fig, (wave, phase) = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={'width_ratios': [1.65, 1]})
    fig.subplots_adjust(left=0.08, right=0.97, top=0.77, bottom=0.16, wspace=0.28)
    for name, color, x, v in curves:
        wave.plot(t, x, lw=1.3, label=name, color=color)
        phase.plot(x, v, lw=1.1, color=color)
        phase.plot(x[-1], v[-1], 'o', color=color, ms=5)
    wave.set(xlabel='Время t', ylabel='x(t)', title='Колебания', xlim=(0, duration))
    phase.set(xlabel='x(t)', ylabel='x′(t)', title='Фазовый портрет проекции (x, x′)')
    wave.legend(loc='upper right', ncol=2)
    for ax in (wave, phase):
        ax.grid(True, alpha=0.25)
    fig.suptitle(f'Вариант 17. ε = {eps:g}, A = {A:g}, ω = {omega:g}, μ = {mu:g}, h = {step:g}\n'
                 f'a₁ = {a1:.7f}, a₂ = {a2:.7f}. История x(t) = {amplitude:g} cos({omega:g}t) при −6 ≤ t ≤ 0')
    RESULTS_DIR.mkdir(exist_ok=True)
    tag = f'eps={eps:g}_A={A:g}_w={omega:g}_mu={mu:g}_B={amplitude:g}_h={step:g}_T={duration:g}'
    fig.savefig(RESULTS_DIR / f'dynamics_{tag}.png', dpi=140)
    return fig
