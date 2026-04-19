import re

QD1_COLUMNS = [
    "Q_D1a",
    "Q_D1b",
    "Q_D1c",
    "Q_D1d",
    "Q_D1e",
    "Q_D1f",
    "Q_D1g",
    "Q_D1h",
    "Q_D1i",
    "Q_D1j",
    "Q_D1k",
    "Q_D1l",
    "Q_D1m",
    "Q_D1n",
    "Q_D1o",
    "Q_D1p",
    "Q_D1q",
]

QD1_SCORE_MAP = {
    "Never": 0,
    "Every year": 1,
    "Every month": 2,
    "Every week": 3,
    "Every day": 4,
}

NON_ANALYTIC_VALUES = {
    "",
    "Don't know",
    "Prefer not to answer",
    "-77",
    "-88",
    "-99",
}

BURDEN_TIER_ORDER = ["Low", "Medium-Low", "Medium-High", "High"]
HAZARD_BUCKET_ORDER = ["0", "1–2", "3–5", "6–8", "9+"]
WORK_ABILITY_ORDER = ["Positive outlook", "Uncertain outlook", "Negative outlook"]
STRESS_ORDER = [
    "Not at all stressful",
    "Not very stressful",
    "A bit stressful",
    "Quite a bit stressful",
    "Extremely stressful",
]
HEALTH_ORDER = ["Excellent", "Very Good", "Good", "Fair", "Poor"]


def normalize_raw_value(value):
    if value is None:
        return None

    value = str(value).strip()

    if value == "":
        return None

    return value


def clean_noc_description(value):
    value = normalize_raw_value(value)
    if value is None or value in NON_ANALYTIC_VALUES:
        return None
    return value


def clean_qd1_response(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None

    if value in QD1_SCORE_MAP:
        return value

    return None


def score_qd1_response(cleaned_value):
    if cleaned_value is None:
        return None
    return QD1_SCORE_MAP.get(cleaned_value)


def clean_qg2(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, None, False

    if value == "Yes":
        return "Yes", True, True

    if value == "No":
        return "No", False, True

    return None, None, False


def clean_qh4(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, None, None, False

    lower = value.lower()

    if lower.startswith("yes, fairly certainly"):
        return value, "Positive outlook", False, True

    if lower.startswith("unlikely to be able"):
        return value, "Negative outlook", True, True

    if (
        lower.startswith("no, not sure whether")
        or lower.startswith("difficult to say because i will have retired")
        or lower.startswith("difficult to say because i will not even want to continue")
    ):
        return value, "Uncertain outlook", True, True

    return value, None, None, False


def clean_qa3(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, None, None, False

    valid_values = set(STRESS_ORDER)
    if value not in valid_values:
        return None, None, None, False

    if value in {"Quite a bit stressful", "Extremely stressful"}:
        return value, "Higher stress", True, True

    return value, "Lower stress", False, True


def _extract_sleep_lower_bound(text):
    lower = text.lower()

    if lower.startswith("less than 4"):
        return 0

    match = re.search(r"(\d+)\s+to\s+less\s+than\s+(\d+)", lower)
    if match:
        return int(match.group(1))

    match = re.search(r"(\d+)\s+hours?\s+or\s+more", lower)
    if match:
        return int(match.group(1))

    return None


def clean_qe2(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, None, None, False

    lower_bound = _extract_sleep_lower_bound(value)
    if lower_bound is None:
        return None, None, None, False

    if lower_bound < 7:
        return value, "Shorter sleep", True, True

    return value, "Adequate/longer sleep", False, True


def sleep_sort_key(label):
    lower_bound = _extract_sleep_lower_bound(label)
    if lower_bound is None:
        return 999
    return lower_bound


def clean_qa1(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, None, False

    normalized_map = {
        "Excellent": ("Excellent", 5),
        "Very Good": ("Very Good", 4),
        "Very good": ("Very Good", 4),
        "Good": ("Good", 3),
        "Fair": ("Fair", 2),
        "Poor": ("Poor", 1),
    }

    result = normalized_map.get(value)
    if result is None:
        return None, None, False

    cleaned_value, order_value = result
    return cleaned_value, order_value, True


def clean_qf3(value):
    value = normalize_raw_value(value)

    if value is None or value in NON_ANALYTIC_VALUES:
        return None, False

    return value, True


def process_qd1_block(row):
    valid_scores = []
    monthly_or_more_hazard_count = 0

    for column in QD1_COLUMNS:
        cleaned_value = clean_qd1_response(row.get(column))
        score = score_qd1_response(cleaned_value)

        if score is not None:
            valid_scores.append(score)

            if cleaned_value in {"Every month", "Every week", "Every day"}:
                monthly_or_more_hazard_count += 1

    valid_qd1_item_count = len(valid_scores)
    missing_qd1_item_count = len(QD1_COLUMNS) - valid_qd1_item_count
    qd1_is_usable_for_burden = valid_qd1_item_count >= 12
    has_usable_qd1 = qd1_is_usable_for_burden

    total_exposure_burden = None
    hazard_count_bucket = None

    if qd1_is_usable_for_burden:
        total_exposure_burden = sum(valid_scores)

        if monthly_or_more_hazard_count == 0:
            hazard_count_bucket = "0"
        elif 1 <= monthly_or_more_hazard_count <= 2:
            hazard_count_bucket = "1–2"
        elif 3 <= monthly_or_more_hazard_count <= 5:
            hazard_count_bucket = "3–5"
        elif 6 <= monthly_or_more_hazard_count <= 8:
            hazard_count_bucket = "6–8"
        else:
            hazard_count_bucket = "9+"
    else:
        monthly_or_more_hazard_count = None

    return {
        "valid_qd1_item_count": valid_qd1_item_count,
        "missing_qd1_item_count": missing_qd1_item_count,
        "qd1_is_usable_for_burden": qd1_is_usable_for_burden,
        "total_exposure_burden": total_exposure_burden,
        "monthly_or_more_hazard_count": monthly_or_more_hazard_count,
        "hazard_count_bucket": hazard_count_bucket,
        "has_usable_qd1": has_usable_qd1,
    }
