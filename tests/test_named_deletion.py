import pytest
from pyexcel import Sheet


@pytest.mark.parametrize("index", [0, 1, 3, -1])
def test_delete_named_column_by_index_preserves_row_names(index):
    data = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
    sheet = Sheet(
        data, colnames=["a", "b", "c", "d"], rownames=["x", "y", "z"]
    )
    expected_data = [row[:] for row in data]
    expected_columns = sheet.colnames[:]
    for row in expected_data:
        del row[index]
    del expected_columns[index]

    sheet.delete_named_column_at(index)

    assert sheet.get_internal_array() == expected_data
    assert sheet.colnames == expected_columns
    assert sheet.rownames == ["x", "y", "z"]
    assert sheet.row["y"] == expected_data[1]


@pytest.mark.parametrize("index", [0, 1, 2, -1])
def test_delete_named_row_by_index_removes_one_label(index):
    data = [[1, 2], [3, 4], [5, 6]]
    sheet = Sheet(data, colnames=["a", "b"], rownames=["x", "y", "z"])
    expected_data = [row[:] for row in data]
    expected_rows = sheet.rownames[:]
    del expected_data[index]
    del expected_rows[index]

    sheet.delete_named_row_at(index)

    assert sheet.get_internal_array() == expected_data
    assert sheet.rownames == expected_rows
    assert sheet.colnames == ["a", "b"]
    for name, row in zip(expected_rows, expected_data):
        assert sheet.row[name] == row


@pytest.mark.parametrize(
    "method", ["delete_named_column_at", "delete_named_row_at"]
)
def test_delete_only_named_axis_item(method):
    sheet = Sheet([[1]], colnames=["a"], rownames=["x"])

    getattr(sheet, method)(0)

    if method == "delete_named_column_at":
        assert sheet.colnames == []
        assert sheet.rownames == ["x"]
    else:
        assert sheet.rownames == []
        assert sheet.colnames == ["a"]


@pytest.mark.parametrize("index", [3, -1])
def test_delete_last_row_after_column_grows(index):
    sheet = Sheet([[10], [20]], rownames=["x", "y"], colnames=["price"])
    sheet.set_column_at(0, [10, 20, 30, 40])

    del sheet.row[index]

    assert sheet.get_internal_array() == [[10], [20], [30]]
    assert sheet.rownames == ["x", "y"]
    assert sheet.colnames == ["price"]


def test_select_columns_removes_unnamed_columns_too():
    sheet = Sheet([[1, 2]], colnames=["a", "b"])
    sheet.extend_rows([[3, 4, 5, 6]])

    sheet.column.select(["a", -1])

    assert sheet.get_internal_array() == [[1, ""], [3, 6]]
    assert sheet.colnames == ["a"]


def test_delete_columns_counts_from_the_end_of_the_data():
    sheet = Sheet([[1, 2, 3, 4]], colnames=["a", "b"], rownames=["x"])

    sheet.delete_columns(iter([-4, -1, 3, -5]))

    assert sheet.get_internal_array() == [[2, 3]]
    assert sheet.colnames == ["b"]
    assert sheet.rownames == ["x"]


def test_extra_names_do_not_make_negative_indices_reach_earlier_rows():
    names = ["a", "b", "c", "d"]
    sheet = Sheet([[1], [2]], rownames=names)

    del sheet.row[-3]
    assert sheet.get_internal_array() == [[1], [2]]
    assert sheet.rownames == ["a", "b", "c", "d"]

    del sheet.row[-1]
    assert sheet.get_internal_array() == [[1]]
    assert sheet.rownames == ["a", "c", "d"]
    assert names == ["a", "b", "c", "d"]


def test_delete_extra_column_names_by_position_and_name():
    sheet = Sheet([[1]], colnames=["a", "b", "c", "d"])

    del sheet.column[3]
    del sheet.column["b", "c"]

    assert sheet.get_internal_array() == [[1]]
    assert sheet.colnames == ["a"]


def test_delete_from_header_only_sheet():
    sheet = Sheet([["a", "b"]], name_columns_by_row=0)

    del sheet.column[-1]

    assert sheet.colnames == ["a"]
