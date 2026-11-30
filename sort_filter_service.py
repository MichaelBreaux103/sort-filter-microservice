# Name: Michael Breaux
# Course: CS361 - Software Engineering I
# Assignment: 7 - Small Pool Implementation
# Description: Sort & Filter microservice.
# Sorts records by date or climbing grade and filters by field.

from flask import Flask, request, jsonify
from datetime import date
import re

app = Flask(__name__)


def grade_key(record):
    """Convert climbing grades to their numeric value."""
    grade = str(record["grade"]).upper()
    match = re.fullmatch(r"V(\d+)", grade)

    if match:
        return int(match.group(1))

    return grade


def sort_records(records, field, order="ascending"):
    """Sort records without changing the original list."""
    reverse = order == "descending"

    if field == "grade":
        return sorted(records, key=grade_key, reverse=reverse)

    if field == "date":
        return sorted(records, key=lambda record: date.fromisoformat(record[field]),
                      reverse=reverse)

    return sorted(records, key=lambda record: record[field], reverse=reverse)


def filter_records(records, field, value):
    """Return only records matching the requested field and value."""

    return [
        record for record in records
        if record.get(field) == value
    ]


def validate_request(data):
    """Check that the request contains the required data."""
    if data is None:
        return "Request body must be JSON."

    if not isinstance(data.get("records", []), list):
        return "records must be a list of objects."

    if not data.get("field"):
        return 'field is required, like "date".'

    return None


def handle_sort(records, field, order):
    """Check that the requested field exists before sorting."""
    for record in records:
        if field not in record:
            message = f"Field '{field}' was not found in the records."
            raise ValueError(message)

    try:
        return sort_records(records, field, order)
    except (ValueError, TypeError):
        message = (
            f"Invalid value in field '{field}'. "
            "Dates must look like 2026-11-08 and grades like V5."
        )
        raise ValueError(message)


def execute_operation(data):
    """Perform the requested sorting or filtering operation."""
    records = data.get("records", [])
    field = data.get("field")

    if data.get("operation") == "sort":
        return handle_sort(records, field, data.get("order", "ascending"))

    if data.get("operation") == "filter":
        return filter_records(records, field, data.get("value"))

    raise ValueError('Invalid operation. Use "sort" or "filter".')


@app.route("/process", methods=["POST"])
def process_records():
    """Receive a JSON request and return the processed records."""
    data = request.get_json(silent=True)
    error = validate_request(data)

    if error:
        return jsonify({"error": error}), 400

    try:
        result = execute_operation(data)
    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify({"records": result}), 200


if __name__ == "__main__":
    app.run(port=5001, debug=True)
