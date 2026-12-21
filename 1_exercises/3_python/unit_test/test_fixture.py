import pytest

@pytest.fixture
def sample_data():
    return [1,2,3,4,5]

def test_sum(sample_data,capsys):
    print(sum(sample_data))
    captured=capsys.readouterr()
    assert captured.out == "15\n"

    assert sum(sample_data) == 15

def test_add():
    assert True