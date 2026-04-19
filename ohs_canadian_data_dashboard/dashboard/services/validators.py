import csv

REQUIRED_FINAL_COLUMNS = [
    "Response_ID",
    "NOC2d_description",
    "Q_G2",
    "Q_H4",
    "Q_A3",
    "Q_E2",
    "Q_A1",
    "Q_F3",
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


def validate_uploaded_file(uploaded_file):
    if uploaded_file is None:
        return False, "No file was uploaded."

    if not uploaded_file.name.lower().endswith(".csv"):
        return False, "Only CSV files are allowed."

    return True, None


def read_csv_header(uploaded_file):
    try:
        uploaded_file.seek(0)
        decoded_lines = uploaded_file.read().decode("utf-8-sig").splitlines()
        reader = csv.reader(decoded_lines)
        header = next(reader, None)
        uploaded_file.seek(0)

        if not header:
            raise ValueError("The CSV file is empty.")

        return header
    except Exception as exc:
        uploaded_file.seek(0)
        raise ValueError(f"Unable to read CSV header: {exc}") from exc


def validate_required_columns(header, required_columns=None):
    required = required_columns or REQUIRED_FINAL_COLUMNS
    header_set = set(header)
    missing = [column for column in required if column not in header_set]

    if missing:
        return False, missing

    return True, []
