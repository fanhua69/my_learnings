
from circle1 import circle_area
from math import pi

import pytest

def test_circle_area():
    assert circle_area(1) == pi
    assert circle_area(0) == 0
    assert round(circle_area(10),5) == 314.15927


@pytest.mark.parametrize("r, rrr", [
    (1, 3.142),
    (2, 12.566),
    (0,0),
])

def test_circle_area_param(r, rrr):
    assert round(circle_area(r), 3) == rrr

@pytest.mark.parametrize("r2, rrr2", [
    (1, 3.142),
    (2, 12.566),
    (0,0),
])
def test_circle_area_2(r2, rrr2):
    assert round(circle_area(r2), 3) == rrr2

@pytest.mark.parametrize("data, result", [
    (1, 3.14),
    (2, 12.57),
    (0,0),
])

def test_3(data, result):
    assert(round(circle_area(data),2) == result)
