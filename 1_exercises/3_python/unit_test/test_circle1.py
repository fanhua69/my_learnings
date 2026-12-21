import unittest
from circle1 import circle_area
from math import pi

class TestCircleArea(unittest.TestCase):
    def test_area(self):
        self.assertAlmostEqual(circle_area(1), pi)
        self.assertAlmostEqual(circle_area(2), pi * (2 ** 2))
        self.assertAlmostEqual(circle_area(0), 0)

    def test_values(self):
        self.assertRaises(ValueError, circle_area, -2)

    def test_types(self):
        self.assertRaises(TypeError, circle_area, "aaa")

if __name__ == '__main__':
    unittest.main()