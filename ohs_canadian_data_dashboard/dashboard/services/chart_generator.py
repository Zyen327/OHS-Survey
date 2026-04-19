from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from django.conf import settings


def ensure_chart_output_dir():
    chart_dir = Path(settings.MEDIA_ROOT) / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    return chart_dir


def build_grouped_bar_plot(labels, values, filename, title, x_label, y_label):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    x_positions = np.arange(len(labels))

    plt.figure(figsize=(12, 6))
    plt.bar(x_positions, values, width=0.6)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.xticks(x_positions, labels, rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_fill_between_chart(labels, values, filename, title, x_label, y_label):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    x_positions = np.arange(len(labels))

    plt.figure(figsize=(12, 6))
    plt.plot(x_positions, values, marker="o")
    plt.fill_between(x_positions, values, alpha=0.35)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.xticks(x_positions, labels)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_eventplot_chart(labels, values, filename, title, x_label, y_label):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    line_data = []
    for count in values:
        line_data.append(list(range(count)))

    plt.figure(figsize=(12, 6))
    plt.eventplot(
        line_data,
        orientation="horizontal",
        lineoffsets=np.arange(len(labels)),
        linelengths=0.8,
    )
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.yticks(np.arange(len(labels)), labels)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_exploded_pie_chart_from_series(
    series, filename, title, explode_label=None, explode_value=0.12
):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    labels = []
    values = []

    for entry in series:
        labels.append(entry["label"])
        values.append(sum(entry["values"]))

    if not values or sum(values) == 0:
        return None

    if explode_label is None and values:
        explode_index = int(np.argmax(values))
    else:
        explode_index = labels.index(explode_label) if explode_label in labels else 0

    explode = [0.0] * len(labels)
    explode[explode_index] = explode_value

    plt.figure(figsize=(8, 8))
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90, explode=explode)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_pie_chart_from_series(series, filename, title):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    labels = []
    values = []

    for entry in series:
        labels.append(entry["label"])
        values.append(sum(entry["values"]))

    if not values or sum(values) == 0:
        return None

    plt.figure(figsize=(8, 8))
    plt.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
    plt.title(title)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_cross_spectral_density_chart_from_series(
    labels, series, filename, title, x_label, y_label
):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    if not series:
        return None

    half_index = max(1, len(series) // 2)
    signal_a = np.sum([entry["values"] for entry in series[:half_index]], axis=0)
    signal_b = np.sum([entry["values"] for entry in series[half_index:]], axis=0)

    if len(signal_b) == 0:
        signal_b = signal_a

    plt.figure(figsize=(12, 6))
    plt.csd(signal_a, signal_b, Fs=1)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_hist_chart_from_counts(labels, values, filename, title, x_label, y_label):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    expanded_values = []
    for index, count in enumerate(values):
        expanded_values.extend([index] * count)

    if not expanded_values:
        return None

    bins = np.arange(len(labels) + 1) - 0.5

    plt.figure(figsize=(10, 6))
    plt.hist(expanded_values, bins=bins)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.xticks(np.arange(len(labels)), labels)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_discrete_distribution_horizontal_bar_chart(
    labels, values, filename, title, x_label, y_label
):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    plt.figure(figsize=(10, max(6, len(labels) * 0.55)))
    plt.barh(labels, values)
    plt.title(title)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.tight_layout()
    plt.savefig(output_path)
    plt.close()

    return f"charts/{filename}"


def build_stem_chart(labels, values, filename, title, x_label, y_label):
    chart_dir = ensure_chart_output_dir()
    output_path = chart_dir / filename

    x_positions = np.arange(len(labels))

    fig, ax = plt.subplots(figsize=(14, 8))
    markerline, stemlines, baseline = ax.stem(x_positions, values)

    plt.setp(markerline, markersize=8)
    plt.setp(stemlines, linewidth=2)
    plt.setp(baseline, linewidth=1.5)

    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(labels, rotation=45, ha="right", rotation_mode="anchor")
    ax.tick_params(axis="x", pad=8)

    fig.subplots_adjust(bottom=0.35)
    fig.savefig(output_path, bbox_inches="tight")
    plt.close(fig)

    return f"charts/{filename}"
