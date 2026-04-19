from django.db import models


class DatasetUpload(models.Model):
    STATUS_UPLOADED = "uploaded"
    STATUS_PROCESSED = "processed"
    STATUS_FAILED = "failed"

    STATUS_CHOICES = [
        (STATUS_UPLOADED, "Uploaded"),
        (STATUS_PROCESSED, "Processed"),
        (STATUS_FAILED, "Failed"),
    ]

    original_filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processing_status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_UPLOADED,
    )
    total_rows_found = models.PositiveIntegerField(default=0)
    rows_inserted = models.PositiveIntegerField(default=0)
    rows_excluded = models.PositiveIntegerField(default=0)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.original_filename} ({self.processing_status})"


class WorkerRecord(models.Model):
    dataset_upload = models.ForeignKey(
        DatasetUpload,
        on_delete=models.CASCADE,
        related_name="worker_records",
    )
    response_id = models.CharField(max_length=100)

    noc2d_description_cleaned = models.TextField(blank=True, null=True)

    valid_qd1_item_count = models.PositiveIntegerField(default=0)
    missing_qd1_item_count = models.PositiveIntegerField(default=0)
    qd1_is_usable_for_burden = models.BooleanField(default=False)
    total_exposure_burden = models.IntegerField(blank=True, null=True)
    monthly_or_more_hazard_count = models.PositiveIntegerField(blank=True, null=True)
    hazard_count_bucket = models.CharField(max_length=20, blank=True, null=True)
    exposure_burden_tier = models.CharField(max_length=20, blank=True, null=True)

    q_g2_cleaned = models.CharField(max_length=20, blank=True, null=True)
    injury_indicator = models.BooleanField(blank=True, null=True)

    q_h4_cleaned = models.TextField(blank=True, null=True)
    future_work_ability_group = models.CharField(max_length=30, blank=True, null=True)
    future_work_risk_flag = models.BooleanField(blank=True, null=True)

    q_a3_cleaned = models.CharField(max_length=50, blank=True, null=True)
    high_stress_group = models.CharField(max_length=20, blank=True, null=True)
    high_stress_flag = models.BooleanField(blank=True, null=True)

    q_e2_cleaned = models.CharField(max_length=50, blank=True, null=True)
    short_sleep_group = models.CharField(max_length=30, blank=True, null=True)
    short_sleep_flag = models.BooleanField(blank=True, null=True)

    q_a1_cleaned = models.CharField(max_length=30, blank=True, null=True)
    q_a1_order = models.IntegerField(blank=True, null=True)

    q_f3_cleaned = models.TextField(blank=True, null=True)

    has_usable_qd1 = models.BooleanField(default=False)
    has_valid_qg2 = models.BooleanField(default=False)
    has_valid_qh4 = models.BooleanField(default=False)
    has_valid_qa3 = models.BooleanField(default=False)
    has_valid_qe2 = models.BooleanField(default=False)
    has_valid_qa1 = models.BooleanField(default=False)
    has_valid_qf3 = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["dataset_upload"]),
            models.Index(fields=["noc2d_description_cleaned"]),
            models.Index(fields=["qd1_is_usable_for_burden"]),
            models.Index(fields=["exposure_burden_tier"]),
            models.Index(fields=["injury_indicator"]),
            models.Index(fields=["future_work_ability_group"]),
            models.Index(fields=["high_stress_flag"]),
            models.Index(fields=["short_sleep_flag"]),
        ]
        ordering = ["id"]

    def __str__(self):
        return f"Response {self.response_id}"
