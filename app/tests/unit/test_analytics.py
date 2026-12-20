import pytest

from app.services.analytics_service import AnalyticsService


@pytest.mark.parametrize(
    "numerator,denominator,expected",
    [
        (80, 100, 80.0),
        (65, 80, 81.25),
        (100, 100, 100.0),
        (0, 100, 0.0),
        (1, 3, 33.33),
        (0, 0, None)
    ]
)
def test_percentage_calculation(
    numerator,
    denominator,
    expected
):

    result = AnalyticsService._calculate_percentage(
        numerator,
        denominator
    )

    assert result == expected