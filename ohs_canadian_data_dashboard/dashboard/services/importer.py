import csv
import io

from dashboard.models import DatasetUpload, WorkerRecord
from .cleaning import (
    clean_noc_description,
    clean_qa1,
    clean_qa3,
    clean_qe2,
    clean_qf3,
    clean_qg2,
    clean_qh4,
    normalize_raw_value,
    process_qd1_block,
)


def build_worker_record_payload(row, dataset_upload):
    response_id = normalize_raw_value(row.get("Response_ID"))

    qd1_data = process_qd1_block(row)
    q_g2_cleaned, injury_indicator, has_valid_qg2 = clean_qg2(row.get("Q_G2"))
    q_h4_cleaned, future_work_ability_group, future_work_risk_flag, has_valid_qh4 = (
        clean_qh4(row.get("Q_H4"))
    )
    q_a3_cleaned, high_stress_group, high_stress_flag, has_valid_qa3 = clean_qa3(
        row.get("Q_A3")
    )
    q_e2_cleaned, short_sleep_group, short_sleep_flag, has_valid_qe2 = clean_qe2(
        row.get("Q_E2")
    )
    q_a1_cleaned, q_a1_order, has_valid_qa1 = clean_qa1(row.get("Q_A1"))
    q_f3_cleaned, has_valid_qf3 = clean_qf3(row.get("Q_F3"))
    noc2d_description_cleaned = clean_noc_description(row.get("NOC2d_description"))

    return {
        "dataset_upload": dataset_upload,
        "response_id": response_id or "",
        "noc2d_description_cleaned": noc2d_description_cleaned,
        "valid_qd1_item_count": qd1_data["valid_qd1_item_count"],
        "missing_qd1_item_count": qd1_data["missing_qd1_item_count"],
        "qd1_is_usable_for_burden": qd1_data["qd1_is_usable_for_burden"],
        "total_exposure_burden": qd1_data["total_exposure_burden"],
        "monthly_or_more_hazard_count": qd1_data["monthly_or_more_hazard_count"],
        "hazard_count_bucket": qd1_data["hazard_count_bucket"],
        "exposure_burden_tier": None,
        "q_g2_cleaned": q_g2_cleaned,
        "injury_indicator": injury_indicator,
        "q_h4_cleaned": q_h4_cleaned,
        "future_work_ability_group": future_work_ability_group,
        "future_work_risk_flag": future_work_risk_flag,
        "q_a3_cleaned": q_a3_cleaned,
        "high_stress_group": high_stress_group,
        "high_stress_flag": high_stress_flag,
        "q_e2_cleaned": q_e2_cleaned,
        "short_sleep_group": short_sleep_group,
        "short_sleep_flag": short_sleep_flag,
        "q_a1_cleaned": q_a1_cleaned,
        "q_a1_order": q_a1_order,
        "q_f3_cleaned": q_f3_cleaned,
        "has_usable_qd1": qd1_data["has_usable_qd1"],
        "has_valid_qg2": has_valid_qg2,
        "has_valid_qh4": has_valid_qh4,
        "has_valid_qa3": has_valid_qa3,
        "has_valid_qe2": has_valid_qe2,
        "has_valid_qa1": has_valid_qa1,
        "has_valid_qf3": has_valid_qf3,
    }


def create_dataset_upload_record(uploaded_file):
    return DatasetUpload.objects.create(
        original_filename=uploaded_file.name,
        processing_status=DatasetUpload.STATUS_UPLOADED,
    )


def load_csv_rows(uploaded_file):
    uploaded_file.seek(0)
    decoded_text = uploaded_file.read().decode("utf-8-sig")
    uploaded_file.seek(0)

    csv_buffer = io.StringIO(decoded_text)
    reader = csv.DictReader(csv_buffer)
    return list(reader)


def bulk_insert_worker_records(payloads):
    records = [WorkerRecord(**payload) for payload in payloads]
    WorkerRecord.objects.bulk_create(records, batch_size=500)
    return len(records)


def assign_exposure_burden_tiers(dataset_upload):
    records = list(
        WorkerRecord.objects.filter(
            dataset_upload=dataset_upload,
            total_exposure_burden__isnull=False,
        ).order_by("total_exposure_burden")
    )

    if not records:
        return

    total_records = len(records)
    q1_index = min(total_records - 1, total_records // 4)
    q2_index = min(total_records - 1, total_records // 2)
    q3_index = min(total_records - 1, (total_records * 3) // 4)

    q1_value = records[q1_index].total_exposure_burden
    q2_value = records[q2_index].total_exposure_burden
    q3_value = records[q3_index].total_exposure_burden

    for record in records:
        score = record.total_exposure_burden

        if score <= q1_value:
            record.exposure_burden_tier = "Low"
        elif score <= q2_value:
            record.exposure_burden_tier = "Medium-Low"
        elif score <= q3_value:
            record.exposure_burden_tier = "Medium-High"
        else:
            record.exposure_burden_tier = "High"

    WorkerRecord.objects.bulk_update(records, ["exposure_burden_tier"], batch_size=500)


def finalize_dataset_upload(
    dataset_upload,
    total_rows_found,
    rows_inserted,
    rows_excluded,
    success=True,
    notes=None,
):
    dataset_upload.total_rows_found = total_rows_found
    dataset_upload.rows_inserted = rows_inserted
    dataset_upload.rows_excluded = rows_excluded
    dataset_upload.processing_status = (
        DatasetUpload.STATUS_PROCESSED if success else DatasetUpload.STATUS_FAILED
    )
    dataset_upload.notes = notes
    dataset_upload.save()


def import_dataset_csv(uploaded_file):
    dataset_upload = create_dataset_upload_record(uploaded_file)

    try:
        rows = load_csv_rows(uploaded_file)
        total_rows_found = len(rows)

        payloads = []
        rows_excluded = 0

        for row in rows:
            response_id = normalize_raw_value(row.get("Response_ID"))
            if response_id is None:
                rows_excluded += 1
                continue

            payloads.append(build_worker_record_payload(row, dataset_upload))

        rows_inserted = bulk_insert_worker_records(payloads)
        assign_exposure_burden_tiers(dataset_upload)

        finalize_dataset_upload(
            dataset_upload=dataset_upload,
            total_rows_found=total_rows_found,
            rows_inserted=rows_inserted,
            rows_excluded=rows_excluded,
            success=True,
            notes="Dataset import completed successfully.",
        )

        return {
            "success": True,
            "dataset_upload_id": dataset_upload.id,
            "total_rows_found": total_rows_found,
            "rows_inserted": rows_inserted,
            "rows_excluded": rows_excluded,
            "message": "CSV imported successfully.",
        }

    except Exception as exc:
        finalize_dataset_upload(
            dataset_upload=dataset_upload,
            total_rows_found=0,
            rows_inserted=0,
            rows_excluded=0,
            success=False,
            notes=str(exc),
        )
        return {
            "success": False,
            "dataset_upload_id": dataset_upload.id,
            "message": f"Import failed: {exc}",
        }
