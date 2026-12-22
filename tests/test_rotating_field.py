import math
import unittest

from labs.rotating_field import axis_sum, phase_currents


class RotatingFieldTest(unittest.TestCase):
    def test_hand_calculation(self):
        x, y = axis_sum(0.30, -0.15, -0.15)
        self.assertAlmostEqual(x, 0.45, delta=1e-12)
        self.assertEqual(y, 0)

    def test_single_winding_and_zero_current(self):
        self.assertEqual(axis_sum(1, 0, 0), (1, 0))
        self.assertEqual(axis_sum(0, 1, 0), (-0.5, math.sqrt(3) / 2))
        self.assertEqual(axis_sum(0, 0, 1), (-0.5, -math.sqrt(3) / 2))
        self.assertEqual(axis_sum(*phase_currents(42, peak=0)), (0, 0))

    def test_both_sequences_against_closed_form(self):
        for deg in range(361):
            a, b, c = phase_currents(deg)
            self.assertAlmostEqual(a + b + c, 0, delta=1e-12)
            for sign, phases in [(1, (a, b, c)), (-1, (a, c, b))]:
                x, y = axis_sum(*phases)
                phi = math.radians(sign * deg)
                self.assertAlmostEqual(x, 0.45 * math.cos(phi), delta=1e-12)
                self.assertAlmostEqual(y, 0.45 * math.sin(phi), delta=1e-12)

    def test_invalid_inputs(self):
        for angle, peak in [(math.inf, 0.3), (math.nan, 0.3), (0, -1), (0, math.nan)]:
            with self.assertRaises(ValueError):
                phase_currents(angle, peak)
