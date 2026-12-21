
import pytest

def divide (a:int, b:int)->int:
    try:
        if(b == 0):
            raise(ZeroDivisionError("david error divided by zero"))
        return a / b
    except ZeroDivisionError as e:
        print(e)
    except Exception as e:
        print (e)
    finally:
        print("finally")
    

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(1,0)




