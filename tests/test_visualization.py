import pytest

from main import validate_config, apply_query_sorting


def sample_config():
    return {
        "visualisation_type": "bar",
        "x_axis": "service",
        "y_axis": "cost",
        "data": [
            {"service": "BigQuery", "cost": 500.0},
            {"service": "Cloud Functions", "cost": 25.0},
        ],
    }


def test_valid_configuration():
    config = sample_config()

    validate_config(config)


def test_invalid_visualization_type():
    config = sample_config()
    config["visualisation_type"] = "scatter"

    with pytest.raises(ValueError):
        validate_config(config)


def test_missing_axis_field():
    config = sample_config()
    config["data"][0].pop("cost")

    with pytest.raises(ValueError):
        validate_config(config)


def test_ascending_sorting():
    config = sample_config()

    result = apply_query_sorting(
        config,
        "List services in ascending order by cost",
    )

    costs = [item["cost"] for item in result["data"]]

    assert costs == [25.0, 500.0]


def test_descending_sorting():
    config = sample_config()

    result = apply_query_sorting(
        config,
        "List services in descending order by cost",
    )

    costs = [item["cost"] for item in result["data"]]

    assert costs == [500.0, 25.0]