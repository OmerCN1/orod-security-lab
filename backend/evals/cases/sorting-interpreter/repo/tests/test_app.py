from app import sort_values, sorted_unique, describe


def test_sort_numbers():
    assert sort_values([3, -1, 2]) == [-1, 2, 3]
    assert sorted_unique([2, 1, 2]) == [1, 2]


def test_strings_and_empty():
    assert describe(['z', 'a']) == {'count': 2, 'values': ['a', 'z']}
    assert sort_values([]) == []
