from django.shortcuts import render

from .forms import UploadCSVForm
from .services.chart_data import (
    get_exposure_burden_distribution,
    get_hazard_count_bucket_distribution,
    get_health_by_burden_tier,
    get_injury_rate_by_burden_tier,
    get_latest_processed_upload,
    get_occupation_exposure_injury_profile,
    get_qf3_event_counts,
    get_sleep_by_burden_tier,
    get_stress_by_burden_tier,
    get_work_ability_by_burden_tier,
)
from .services.chart_generator import (
    build_cross_spectral_density_chart_from_series,
    build_discrete_distribution_horizontal_bar_chart,
    build_eventplot_chart,
    build_exploded_pie_chart_from_series,
    build_fill_between_chart,
    build_grouped_bar_plot,
    build_hist_chart_from_counts,
    build_pie_chart_from_series,
    build_stem_chart,
)
from .services.importer import import_dataset_csv
from .services.validators import (
    read_csv_header,
    validate_required_columns,
    validate_uploaded_file,
)


def upload_view(request):
    message = None
    error = None

    if request.method == "POST":
        form = UploadCSVForm(request.POST, request.FILES)
        uploaded_file = request.FILES.get("csv_file")

        is_valid_file, file_error = validate_uploaded_file(uploaded_file)
        if not is_valid_file:
            error = file_error
        else:
            try:
                header = read_csv_header(uploaded_file)
                has_required_columns, missing_columns = validate_required_columns(
                    header
                )

                if not has_required_columns:
                    error = "Missing required columns: " + ", ".join(missing_columns)
                else:
                    result = import_dataset_csv(uploaded_file)
                    if result["success"]:
                        message = (
                            f"{result['message']} "
                            f"Rows found: {result['total_rows_found']}, "
                            f"inserted: {result['rows_inserted']}, "
                            f"excluded: {result['rows_excluded']}."
                        )
                    else:
                        error = result["message"]
            except ValueError as exc:
                error = str(exc)

        form = UploadCSVForm()
    else:
        form = UploadCSVForm()

    return render(
        request,
        "upload.html",
        {
            "form": form,
            "message": message,
            "error": error,
        },
    )


def dashboard_view(request):
    latest_upload = get_latest_processed_upload()
    charts = []
    error = None

    if latest_upload is None:
        error = "No processed dataset is available yet."
        return render(
            request,
            "dashboard.html",
            {
                "charts": charts,
                "error": error,
                "latest_upload": None,
            },
        )

    exposure_data = get_exposure_burden_distribution(latest_upload)
    if exposure_data["labels"] and exposure_data["values"]:
        charts.append(
            {
                "title": "How Heavy Workers’ Total Hazard Exposure Is",
                "description": "This chart shows how total workplace hazard exposure is distributed across workers in the dataset.",
                "image_path": build_grouped_bar_plot(
                    labels=exposure_data["labels"],
                    values=exposure_data["values"],
                    filename="01_exposure_burden_distribution.png",
                    title="How Heavy Workers’ Total Hazard Exposure Is",
                    x_label="Total Exposure Burden Score Range",
                    y_label="Number of Workers",
                ),
            }
        )

    hazard_count_data = get_hazard_count_bucket_distribution(latest_upload)
    if hazard_count_data["labels"] and hazard_count_data["values"]:
        charts.append(
            {
                "title": "How Many Different Hazards Workers Face Regularly",
                "description": "This chart shows how many different hazard types workers face on a recurring basis.",
                "image_path": build_eventplot_chart(
                    labels=hazard_count_data["labels"],
                    values=hazard_count_data["values"],
                    filename="02_regular_hazard_count_distribution.png",
                    title="How Many Different Hazards Workers Face Regularly",
                    x_label="Worker Occurrences",
                    y_label="Regular Hazard Count Category",
                ),
            }
        )

    injury_rate_data = get_injury_rate_by_burden_tier(latest_upload)
    if injury_rate_data["labels"] and injury_rate_data["values"]:
        charts.append(
            {
                "title": "Injury Rate at Low, Medium, and High Exposure Levels",
                "description": "This chart compares injury rates across exposure burden tiers to show how injury risk changes as burden increases.",
                "image_path": build_fill_between_chart(
                    labels=injury_rate_data["labels"],
                    values=injury_rate_data["values"],
                    filename="03_injury_rate_by_burden_tier.png",
                    title="Injury Rate at Low, Medium, and High Exposure Levels",
                    x_label="Exposure Burden Tier",
                    y_label="Injury Rate (%)",
                ),
            }
        )

    work_ability_data = get_work_ability_by_burden_tier(latest_upload)
    if work_ability_data["labels"] and work_ability_data["series"]:
        charts.append(
            {
                "title": "Hazard Exposure and Ability to Keep Doing the Job",
                "description": "This chart shows how workers’ outlook on continuing in their job changes across hazard exposure levels.",
                "image_path": build_exploded_pie_chart_from_series(
                    series=work_ability_data["series"],
                    filename="04_work_ability_by_burden_tier.png",
                    title="Hazard Exposure and Ability to Keep Doing the Job",
                ),
            }
        )

    stress_data = get_stress_by_burden_tier(latest_upload)
    if stress_data["labels"] and stress_data["series"]:
        charts.append(
            {
                "title": "Stress Levels at Different Hazard Exposure Levels",
                "description": "This chart shows how reported stress patterns vary across hazard exposure levels.",
                "image_path": build_cross_spectral_density_chart_from_series(
                    labels=stress_data["labels"],
                    series=stress_data["series"],
                    filename="05_stress_by_burden_tier.png",
                    title="Stress Levels at Different Hazard Exposure Levels",
                    x_label="Frequency",
                    y_label="Cross Spectral Density",
                ),
            }
        )

    sleep_data = get_sleep_by_burden_tier(latest_upload)
    if sleep_data["labels"] and sleep_data["values"]:
        charts.append(
            {
                "title": "Sleep Patterns of Workers in High-Exposure Jobs",
                "description": "This chart compares shorter sleep and adequate or longer sleep among workers in high-exposure conditions.",
                "image_path": build_hist_chart_from_counts(
                    labels=sleep_data["labels"],
                    values=sleep_data["values"],
                    filename="06_sleep_by_burden_tier.png",
                    title="Sleep Patterns of Workers in High-Exposure Jobs",
                    x_label="Sleep Group",
                    y_label="Number of Workers",
                ),
            }
        )

    health_data = get_health_by_burden_tier(latest_upload)
    if health_data["labels"] and health_data["series"]:
        charts.append(
            {
                "title": "Overall Health at Different Hazard Exposure Levels",
                "description": "This chart shows how overall self-rated health patterns vary across hazard exposure levels.",
                "image_path": build_pie_chart_from_series(
                    series=health_data["series"],
                    filename="07_health_by_burden_tier.png",
                    title="Overall Health at Different Hazard Exposure Levels",
                ),
            }
        )

    qf3_data = get_qf3_event_counts(latest_upload)
    if qf3_data["labels"] and qf3_data["values"]:
        charts.append(
            {
                "title": "Most Common Types of Reported Injury or Incident Events",
                "description": "This chart highlights the most common detailed injury or incident event types reported in the dataset.",
                "image_path": build_stem_chart(
                    labels=qf3_data["labels"],
                    values=qf3_data["values"],
                    filename="08_qf3_event_counts.png",
                    title="Most Common Types of Reported Injury or Incident Events",
                    x_label="Event Type",
                    y_label="Number of Responses",
                ),
            }
        )

    occupation_data = get_occupation_exposure_injury_profile(latest_upload)
    if occupation_data["labels"] and occupation_data["y_values"]:
        charts.append(
            {
                "title": "Which Occupations Have the Highest Exposure and Injury Risk",
                "description": "This chart compares occupations by exposure burden and injury risk to show where risk is most concentrated.",
                "image_path": build_discrete_distribution_horizontal_bar_chart(
                    labels=occupation_data["labels"],
                    values=occupation_data["y_values"],
                    filename="09_occupation_exposure_injury_profile.png",
                    title="Which Occupations Have the Highest Exposure and Injury Risk",
                    x_label="Injury Rate (%)",
                    y_label="Occupation",
                ),
            }
        )

    if not charts:
        error = "No usable chart data was found for the latest upload."

    return render(
        request,
        "dashboard.html",
        {
            "charts": charts,
            "error": error,
            "latest_upload": latest_upload,
        },
    )
