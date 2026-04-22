from gemma.db import find_correction

DEFAULT_RULES: dict = {
    "식비": [
        "스타벅스", "starbucks", "치킨", "맥도날드", "mcdonalds",
        "배달의민족", "배민", "쿠팡이츠", "김밥", "라면",
        "커피", "카페", "cafe", "식당", "밥", "점심", "저녁",
    ],
    "교통": [
        "버스", "지하철", "택시", "카카오택시", "티머니", "주유", "기름",
    ],
    "쇼핑": [
        "쿠팡", "coupang", "무신사", "올리브영", "다이소", "마트", "편의점",
    ],
    "문화": [
        "영화", "넷플릭스", "netflix", "유튜브", "youtube",
        "게임", "콘서트",
    ],
    "주거": [
        "월세", "관리비", "전기", "수도", "가스", "인터넷",
    ],
    "건강": [
        "약국", "병원", "헬스", "운동",
    ],
    "교육": [
        "학원", "강의", "책", "인강",
    ],
}

VALID_CATEGORIES = set(DEFAULT_RULES.keys()) | {"기타"}


def categorize(description: str) -> str:
    desc = description.strip()

    correction = find_correction(desc)
    if correction:
        return correction

    desc_lower = desc.lower()
    best_keyword = ""
    best_category = "기타"

    for category, keywords in DEFAULT_RULES.items():
        for keyword in keywords:
            if keyword.lower() in desc_lower and len(keyword) > len(best_keyword):
                best_keyword = keyword
                best_category = category

    return best_category
