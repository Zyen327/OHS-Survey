from collections import Counter, defaultdict

from dashboard.models import DatasetUpload, WorkerRecord
from .cleaning import (
    BURDEN_TIER_ORDER,
    HAZARD_BUCKET_ORDER,
    HEALTH_ORDER,
    STRESS_ORDER,
    WORK_ABILITY_ORDER,
)

MIN_GROUP_SIZE = 30


def get_latest_processed_upload():
    return (
        DatasetUpload.objects.filter(processing_status=DatasetUpload.STATUS_PROCESSED)
        .order_by("-uploaded_at")
        .first()
    )


def get_exposure_burden_distribution(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_usable_qd1=True,
        total_exposure_burden__isnull=False,
    ).values_list("total_exposure_burden", flat=True)

    bins = [
        (0, 4, "0–4"),
        (5, 9, "5–9"),
        (10, 14, "10–14"),
        (15, 19, "15–19"),
        (20, 24, "20–24"),
        (25, 29, "25–29"),
        (30, 34, "30–34"),
        (35, 39, "35–39"),
        (40, 44, "40–44"),
        (45, 999, "45+"),
    ]

    bin_counts = {label: 0 for _, _, label in bins}

    for score in records:
        for low, high, label in bins:
            if low <= score <= high:
                bin_counts[label] += 1
                break

    labels = [label for _, _, label in bins]
    values = [bin_counts[label] for label in labels]

    return {
        "labels": labels,
        "values": values,
    }


def get_hazard_count_bucket_distribution(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_usable_qd1=True,
        hazard_count_bucket__isnull=False,
    ).values_list("hazard_count_bucket", flat=True)

    bucket_counts = {bucket: 0 for bucket in HAZARD_BUCKET_ORDER}
    for bucket in records:
        if bucket in bucket_counts:
            bucket_counts[bucket] += 1

    return {
        "labels": HAZARD_BUCKET_ORDER,
        "values": [bucket_counts[bucket] for bucket in HAZARD_BUCKET_ORDER],
    }


def get_injury_rate_by_burden_tier(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_usable_qd1=True,
        has_valid_qg2=True,
        exposure_burden_tier__isnull=False,
    ).values("exposure_burden_tier", "injury_indicator")

    totals = {tier: 0 for tier in BURDEN_TIER_ORDER}
    injured = {tier: 0 for tier in BURDEN_TIER_ORDER}

    for record in records:
        tier = record["exposure_burden_tier"]
        if tier not in totals:
            continue
        totals[tier] += 1
        if record["injury_indicator"]:
            injured[tier] += 1

    labels = []
    values = []

    for tier in BURDEN_TIER_ORDER:
        if totals[tier] > 0:
            labels.append(tier)
            values.append(round((injured[tier] / totals[tier]) * 100, 2))

    return {"labels": labels, "values": values}


def _build_stacked_distribution(
    dataset_upload, validity_field, category_field, category_order
):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_usable_qd1=True,
        exposure_burden_tier__isnull=False,
        **{validity_field: True},
    ).values("exposure_burden_tier", category_field)

    tier_totals = {tier: 0 for tier in BURDEN_TIER_ORDER}
    counts = {
        category: {tier: 0 for tier in BURDEN_TIER_ORDER} for category in category_order
    }

    for record in records:
        tier = record["exposure_burden_tier"]
        category = record[category_field]
        if tier not in BURDEN_TIER_ORDER or category not in counts:
            continue
        tier_totals[tier] += 1
        counts[category][tier] += 1

    labels = [tier for tier in BURDEN_TIER_ORDER if tier_totals[tier] > 0]
    series = []

    for category in category_order:
        values = []
        has_non_zero = False

        for tier in labels:
            if tier_totals[tier] == 0:
                value = 0
            else:
                value = round((counts[category][tier] / tier_totals[tier]) * 100, 2)

            if value > 0:
                has_non_zero = True
            values.append(value)

        if has_non_zero:
            series.append({"label": category, "values": values})

    return {"labels": labels, "series": series}


def get_work_ability_by_burden_tier(dataset_upload):
    return _build_stacked_distribution(
        dataset_upload=dataset_upload,
        validity_field="has_valid_qh4",
        category_field="future_work_ability_group",
        category_order=WORK_ABILITY_ORDER,
    )


def get_stress_by_burden_tier(dataset_upload):
    return _build_stacked_distribution(
        dataset_upload=dataset_upload,
        validity_field="has_valid_qa3",
        category_field="q_a3_cleaned",
        category_order=STRESS_ORDER,
    )


def get_sleep_by_burden_tier(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_usable_qd1=True,
        has_valid_qe2=True,
        exposure_burden_tier="High",
    ).values_list("short_sleep_group", flat=True)

    if not records:
        records = WorkerRecord.objects.filter(
            dataset_upload=dataset_upload,
            has_usable_qd1=True,
            has_valid_qe2=True,
        ).values_list("short_sleep_group", flat=True)

    counts = {"Shorter sleep": 0, "Adequate/longer sleep": 0}
    for value in records:
        if value in counts:
            counts[value] += 1

    return {
        "labels": ["Shorter sleep", "Adequate/longer sleep"],
        "values": [counts["Shorter sleep"], counts["Adequate/longer sleep"]],
    }


def get_health_by_burden_tier(dataset_upload):
    return _build_stacked_distribution(
        dataset_upload=dataset_upload,
        validity_field="has_valid_qa1",
        category_field="q_a1_cleaned",
        category_order=HEALTH_ORDER,
    )


def get_qf3_event_counts(dataset_upload):
    values = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        has_valid_qf3=True,
        q_f3_cleaned__isnull=False,
    ).values_list("q_f3_cleaned", flat=True)

    counts = Counter(values)
    sorted_items = sorted(counts.items(), key=lambda item: item[1], reverse=True)

    short_label_map = {
        "Overexertion, bodily reaction, repetitive motion": "Overexertion / repetitive motion",
        "Struck by object, struck against object, caught in object, rubbed or abraded or other contact with object/equipment": "Struck / caught / contact",
        "Fall on same level, fall to lower level or other fall": "Falls",
        "Other event or exposure": "Other event / exposure",
        "Exposure to harmful substances": "Harmful substances",
        "Assaults and violent acts": "Violence / assault",
        "Transportation accidents": "Transport accidents",
        "Working in a confined space": "Confined space",
        "Fires and explosions": "Fires / explosions",
    }

    labels = []
    chart_values = []

    for label, value in sorted_items:
        labels.append(short_label_map.get(label, label))
        chart_values.append(value)

    return {
        "labels": labels,
        "values": chart_values,
    }


def get_occupation_exposure_injury_profile(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        noc2d_description_cleaned__isnull=False,
        noc2d_description_cleaned__gt="",
        has_usable_qd1=True,
        has_valid_qg2=True,
    ).values(
        "noc2d_description_cleaned",
        "total_exposure_burden",
        "injury_indicator",
    )

    grouped = defaultdict(lambda: {"count": 0, "burden_sum": 0, "injured": 0})

    for record in records:
        occupation = record["noc2d_description_cleaned"]
        grouped[occupation]["count"] += 1
        grouped[occupation]["burden_sum"] += record["total_exposure_burden"] or 0
        if record["injury_indicator"]:
            grouped[occupation]["injured"] += 1

    rows = []
    for occupation, stats in grouped.items():
        if stats["count"] < MIN_GROUP_SIZE:
            continue
        avg_burden = stats["burden_sum"] / stats["count"]
        injury_rate = (stats["injured"] / stats["count"]) * 100
        combined_rank = avg_burden + injury_rate
        rows.append(
            {
                "occupation": occupation,
                "avg_burden": round(avg_burden, 2),
                "injury_rate": round(injury_rate, 2),
                "count": stats["count"],
                "combined_rank": combined_rank,
            }
        )

    rows.sort(key=lambda item: item["combined_rank"], reverse=True)
    rows = rows[:15]

    return {
        "labels": [row["occupation"] for row in rows],
        "x_values": [row["avg_burden"] for row in rows],
        "y_values": [row["injury_rate"] for row in rows],
        "sizes": [row["count"] * 6 for row in rows],
    }


def get_pressure_index_by_occupation(dataset_upload):
    records = WorkerRecord.objects.filter(
        dataset_upload=dataset_upload,
        noc2d_description_cleaned__isnull=False,
        noc2d_description_cleaned__gt="",
    ).values(
        "noc2d_description_cleaned",
        "has_usable_qd1",
        "total_exposure_burden",
        "has_valid_qg2",
        "injury_indicator",
        "has_valid_qa3",
        "high_stress_flag",
        "has_valid_qe2",
        "short_sleep_flag",
        "has_valid_qh4",
        "future_work_risk_flag",
    )

    grouped = defaultdict(
        lambda: {
            "qd1_count": 0,
            "burden_sum": 0,
            "qg2_count": 0,
            "injured": 0,
            "qa3_count": 0,
            "high_stress": 0,
            "qe2_count": 0,
            "short_sleep": 0,
            "qh4_count": 0,
            "future_risk": 0,
        }
    )

    for record in records:
        occupation = record["noc2d_description_cleaned"]
        stats = grouped[occupation]

        if record["has_usable_qd1"] and record["total_exposure_burden"] is not None:
            stats["qd1_count"] += 1
            stats["burden_sum"] += record["total_exposure_burden"]

        if record["has_valid_qg2"]:
            stats["qg2_count"] += 1
            if record["injury_indicator"]:
                stats["injured"] += 1

        if record["has_valid_qa3"]:
            stats["qa3_count"] += 1
            if record["high_stress_flag"]:
                stats["high_stress"] += 1

        if record["has_valid_qe2"]:
            stats["qe2_count"] += 1
            if record["short_sleep_flag"]:
                stats["short_sleep"] += 1

        if record["has_valid_qh4"]:
            stats["qh4_count"] += 1
            if record["future_work_risk_flag"]:
                stats["future_risk"] += 1

    rows = []
    for occupation, stats in grouped.items():
        if not all(
            count >= MIN_GROUP_SIZE
            for count in [
                stats["qd1_count"],
                stats["qg2_count"],
                stats["qa3_count"],
                stats["qe2_count"],
                stats["qh4_count"],
            ]
        ):
            continue

        avg_burden = stats["burden_sum"] / stats["qd1_count"]
        injury_rate = stats["injured"] / stats["qg2_count"]
        high_stress_share = stats["high_stress"] / stats["qa3_count"]
        short_sleep_share = stats["short_sleep"] / stats["qe2_count"]
        future_risk_share = stats["future_risk"] / stats["qh4_count"]

        rows.append(
            {
                "occupation": occupation,
                "avg_burden": avg_burden,
                "injury_rate": injury_rate,
                "high_stress_share": high_stress_share,
                "short_sleep_share": short_sleep_share,
                "future_risk_share": future_risk_share,
            }
        )

    if not rows:
        return {"labels": [], "values": []}

    def normalize(values):
        min_value = min(values)
        max_value = max(values)
        if max_value == min_value:
            return [0.0 for _ in values]
        return [(value - min_value) / (max_value - min_value) for value in values]

    burden_norm = normalize([row["avg_burden"] for row in rows])
    injury_norm = normalize([row["injury_rate"] for row in rows])
    stress_norm = normalize([row["high_stress_share"] for row in rows])
    sleep_norm = normalize([row["short_sleep_share"] for row in rows])
    future_norm = normalize([row["future_risk_share"] for row in rows])

    for index, row in enumerate(rows):
        row["pressure_index"] = round(
            (
                burden_norm[index]
                + injury_norm[index]
                + stress_norm[index]
                + sleep_norm[index]
                + future_norm[index]
            )
            / 5,
            4,
        )

    rows.sort(key=lambda item: item["pressure_index"], reverse=True)
    rows = rows[:15]

    return {
        "labels": [row["occupation"] for row in rows],
        "values": [row["pressure_index"] for row in rows],
    }
