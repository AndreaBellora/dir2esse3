import math

import pandas as pd


def compute_grade(
    row: pd.Series,
    *,
    is_italian: bool = True,
    do_rounding: bool = True,
):
    """Convert a Moodle grade into the grade to insert in Esse3."""

    grade_prefix = "Valutazione" if is_italian else "Grade"

    grade_columns = [
        column
        for column in row.index
        if column.startswith(grade_prefix)
    ]

    if not grade_columns:
        raise ValueError(
            f"No Moodle grade column found starting with "
            f"{grade_prefix!r}."
        )

    grade = row[grade_columns[0]]

    if is_italian and isinstance(grade, str):
        grade = float(grade.replace(",", "."))

    if pd.isna(grade):
        return None

    grade = float(grade)

    if grade >= 30.5:
        return 31

    if grade >= 18:
        if do_rounding:
            return math.floor(grade + 0.5)
        return grade

    return 0


def compute_grade_idonid(
    row: pd.Series,
    *,
    is_italian: bool = True,
):
    """Convert a Moodle grade into the grade to insert in Esse3."""

    grade_prefix = "Valutazione" if is_italian else "Grade"

    grade_columns = [
        column
        for column in row.index
        if column.startswith(grade_prefix)
    ]

    if not grade_columns:
        raise ValueError(
            f"No Moodle grade column found starting with "
            f"{grade_prefix!r}."
        )

    grade = row[grade_columns[0]]

    if is_italian and isinstance(grade, str):
        grade = float(grade.replace(",", "."))

    if pd.isna(grade):
        return None

    grade = float(grade)

    if grade >= 6:
        return 'IDO'

    return 'NID'