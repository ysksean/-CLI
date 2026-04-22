import pytest
from gemma.categorizer import categorize, VALID_CATEGORIES


SAMPLES = [
    ("스타벅스 아메리카노", "식비"),
    ("카카오택시", "교통"),
    ("쿠팡 주문", "쇼핑"),
    ("넷플릭스 구독", "문화"),
    ("월세", "주거"),
    ("약국", "건강"),
    ("인강 결제", "교육"),
    ("버스비", "교통"),
    ("치킨 배달", "식비"),
    ("다이소", "쇼핑"),
]


@pytest.mark.parametrize("description,expected", SAMPLES)
def test_keyword_categorization(description, expected):
    result = categorize(description)
    assert result == expected, f"'{description}' -> '{result}', expected '{expected}'"


def test_english_keywords():
    assert categorize("YouTube Premium") == "문화"
    assert categorize("Netflix 구독") == "문화"
    assert categorize("Starbucks Latte") == "식비"


def test_no_match_returns_other():
    assert categorize("알 수 없는 지출") == "기타"


def test_longest_match_wins():
    assert categorize("카카오택시 이용") == "교통"


def test_valid_categories_include_other():
    assert "기타" in VALID_CATEGORIES
    assert "식비" in VALID_CATEGORIES
    assert len(VALID_CATEGORIES) == 8
