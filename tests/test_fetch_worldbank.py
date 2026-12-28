from unittest.mock import MagicMock, patch

import pytest

from src.fetch_worldbank import fetch_indicator, fetch_many

SAMPLE_RESPONSE = [
    {"page": 1, "pages": 1, "per_page": 200, "total": 3},
    [
        {"indicator": {"id": "X"}, "country": {"value": "Nepal"}, "date": "2023", "value": 26.2},
        {"indicator": {"id": "X"}, "country": {"value": "Nepal"}, "date": "2022", "value": None},
        {"indicator": {"id": "X"}, "country": {"value": "Nepal"}, "date": "2021", "value": 22.3},
    ],
]


def _mock_response(json_body):
    mock = MagicMock()
    mock.json.return_value = json_body
    mock.raise_for_status.return_value = None
    return mock


@patch("src.fetch_worldbank.requests.get")
def test_fetch_indicator_drops_null_values_and_sorts_oldest_first(mock_get):
    mock_get.return_value = _mock_response(SAMPLE_RESPONSE)

    result = fetch_indicator("NPL", "X")

    assert [r["date"] for r in result] == ["2021", "2023"]
    assert all(r["value"] is not None for r in result)


@patch("src.fetch_worldbank.requests.get")
def test_fetch_indicator_raises_on_malformed_response(mock_get):
    mock_get.return_value = _mock_response({"not": "a list"})

    with pytest.raises(ValueError):
        fetch_indicator("NPL", "X")


@patch("src.fetch_worldbank.requests.get")
def test_fetch_many_queries_each_country(mock_get):
    mock_get.return_value = _mock_response(SAMPLE_RESPONSE)

    result = fetch_many(["NPL", "IND"], "X")

    assert set(result.keys()) == {"NPL", "IND"}
    assert mock_get.call_count == 2


@patch("src.fetch_worldbank.requests.get")
def test_fetch_indicator_follows_pagination(mock_get):
    mock_get.side_effect = [
        _mock_response([{"pages": 2}, [{"date": "2025", "value": 32.3}]]),
        _mock_response([{"pages": 2}, [{"date": "2024", "value": 26.0}]]),
    ]
    result = fetch_indicator("NPL", "X", per_page=1)
    assert [r["date"] for r in result] == ["2024", "2025"]
    assert mock_get.call_args_list[1].kwargs["params"]["page"] == 2
