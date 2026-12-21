
from math import pi
from typing import Any

from typeguard import typechecked

@typechecked
def circle_area(r:Any):

    if type(r) not in [float, int]:
        raise TypeError("type float,int is needed")
    
    if (r < 0):
        raise ValueError("Value is negtive")
    
    try:
        return pi * r * r;
    except ValueError:
        raise ValueError(" Value is wrong")
    except:
        raise Exception("Unknown error")
    finally:
        print("logged area")




