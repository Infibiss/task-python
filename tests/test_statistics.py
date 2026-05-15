from app.services.analytics import calculate_axis_statistics


def test_calculate_axis_statistics_returns_empty_stats_for_no_samples():
    result = calculate_axis_statistics([])

    assert result == {
        "x": {"min": None, "max": None, "count": 0, "sum": 0.0, "median": None},
        "y": {"min": None, "max": None, "count": 0, "sum": 0.0, "median": None},
        "z": {"min": None, "max": None, "count": 0, "sum": 0.0, "median": None},
    }


def test_calculate_axis_statistics_summarizes_each_axis_independently():
    result = calculate_axis_statistics(
        [
            {"x": 1.0, "y": 10.0, "z": -2.0},
            {"x": 5.0, "y": 2.0, "z": -4.0},
            {"x": 3.0, "y": 6.0, "z": 8.0},
        ]
    )

    assert result["x"] == {"min": 1.0, "max": 5.0, "count": 3, "sum": 9.0, "median": 3.0}
    assert result["y"] == {"min": 2.0, "max": 10.0, "count": 3, "sum": 18.0, "median": 6.0}
    assert result["z"] == {"min": -4.0, "max": 8.0, "count": 3, "sum": 2.0, "median": -2.0}


def test_calculate_axis_statistics_uses_average_for_even_median():
    result = calculate_axis_statistics(
        [
            {"x": 1.0, "y": 1.0, "z": 1.0},
            {"x": 4.0, "y": 4.0, "z": 4.0},
        ]
    )

    assert result["x"]["median"] == 2.5
    assert result["y"]["median"] == 2.5
    assert result["z"]["median"] == 2.5
