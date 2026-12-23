"""Проверки для варианта 17. Запуск из DPartition: python -m unittest discover -s python/src/test."""

import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'main'))

from dynamics import integrate
from equation import characteristic, characteristic_derivative
from hopf import cycle_parameters, normal_form
from node import PAIRS, find_node, pair_intersections
from partition import count_unstable_roots


class PartitionTest(unittest.TestCase):
    def test_zero_root(self):
        for a1, a2, expected in ((-2, 1, [3, 4]), (-0.5, -0.5, [1, 0])):
            n = count_unstable_roots(0.5, 1, [a1, a1], [a2 - 0.01, a2 + 0.01])
            np.testing.assert_array_equal(n, expected)
            self.assertEqual(n[0] - n[1], np.sign(characteristic_derivative(0, a1, a2, 0.5, 1)))

    def test_node(self):
        point, eps, A, w, _ = find_node()
        self.assertAlmostEqual(eps, 0.4407427110, places=9)
        self.assertGreater(abs(w[1] - 3 * w[0]), 0.02)
        with self.assertRaises(ValueError):
            normal_form(eps, A, w[0])
        for h in (0, 0.002):
            pairs = pair_intersections(point, eps + h, A, w)
            for x, (i, j) in zip(pairs, PAIRS):
                np.testing.assert_allclose(x[2:], w[[i, j]], atol=0.005)
                np.testing.assert_allclose(characteristic(1j * x[2:], *x[:2], eps + h, A), 0, atol=1e-10)
            if h == 0:
                np.testing.assert_allclose(pairs[:, :2], np.tile(point, (3, 1)), atol=1e-10)

    def test_fixed_A(self):
        point, eps, A, w, _ = find_node(0.5)
        self.assertEqual(A, 0.5)
        np.testing.assert_allclose(characteristic(1j * w, *point, eps, A), 0, atol=1e-10)

    def test_resonance(self):
        for j, expected in ((1, 1.3228988678), (2, 0.2263624910)):
            point, eps, A, w, direction = find_node(resonance=j)
            self.assertAlmostEqual(A, expected, places=9)
            self.assertAlmostEqual(w[j], 3 * w[0], places=11)
            np.testing.assert_allclose(characteristic(1j * w, *point, eps, A), 0, atol=1e-10)
            sides = point[:, None] + direction[:, None] * np.array([-0.0015, 0.0015])
            np.testing.assert_array_equal(count_unstable_roots(eps, A, *sides, step=0.00005), [0, 6])


class DynamicsTest(unittest.TestCase):
    def test_hopf(self):
        for omega, mu, stable, period in ((1.2, 0.001, True, 5.242079), (1, -0.001, False, 6.285328)):
            data = normal_form(0.5, 1, omega)
            self.assertEqual(data['stable'], stable)
            r2, frequency = cycle_parameters(omega, mu, data)
            self.assertGreater(r2, 0)
            self.assertAlmostEqual(2 * np.pi / frequency, period, places=5)
            self.assertLess(cycle_parameters(omega, -mu, data)[0], 0)

    def test_history(self):
        # x = 1 — точное постоянное решение при a₁ + a₂ = 2 и ω = 0.
        for method in ('euler', 'heun'):
            t, x, v = integrate(0.5, 1, 1.5, 0.5, 0, 1, 0.01, 12, method)
            self.assertEqual(t[-1], 12)
            np.testing.assert_array_equal(x, 1)
            np.testing.assert_array_equal(v, 0)

    def test_step(self):
        for step in (0, -0.1, 0.03, np.nan):
            with self.assertRaises(ValueError):
                integrate(0.5, 1, 0, 0, 1.2, 0.04, step, 12, 'heun')

    def test_convergence(self):
        # Интервал длиннее обеих задержек. Сравниваем только в общих узлах сеток.
        for method, order in (('euler', 1), ('heun', 2)):
            solutions = [integrate(0.5, 1, 0.87, 0.01, 1.2, 0.04, h, 24, method)[1]
                         for h in (0.01, 0.005, 0.0025)]
            errors = [max(abs(x - y[::2])) for x, y in zip(solutions, solutions[1:])]
            self.assertAlmostEqual(np.log2(errors[0] / errors[1]), order, delta=0.15)


if __name__ == '__main__':
    unittest.main()
