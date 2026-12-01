
import logging
import shutil
from pathlib import Path
from typing import Callable, Literal

import openpyxl
import pandas as pd

from dir2esse3.grading import compute_grade_idonid

logger = logging.getLogger(__name__)

DuplicatePolicy = Literal["highest", "latest"]

ITALIAN_MONTHS = {
    "gennaio": "January",
    "febbraio": "February",
    "marzo": "March",
    "aprile": "April",
    "maggio": "May",
    "giugno": "June",
    "luglio": "July",
    "agosto": "August",
    "settembre": "September",
    "ottobre": "October",
    "novembre": "November",
    "dicembre": "December",
}


def _parse_completed_dates(
    dates: pd.Series,
    is_italian: bool,
) -> pd.Series:
    """Parse Moodle completion dates, including Italian month names."""

    if is_italian:
        dates = dates.astype("string").str.lower()

        for italian, english in ITALIAN_MONTHS.items():
            dates = dates.str.replace(
                italian,
                english,
                regex=False,
            )

    return pd.to_datetime(
        dates,
        format="mixed",
        errors="coerce",
        dayfirst=True,
    )


def insert_grades(
    moodle_results_file: str | Path,
    esse3_file: str | Path,
    compute_grade_fn: Callable | None = None,
    output_file: str | Path | None = None,
    duplicate_policy: DuplicatePolicy = "highest",
) -> Path:
    """
    Insert grades from a Moodle results file into an Esse3 workbook.

    The original Esse3 file is preserved. The output is written to a
    copy whose name ends with '_with_grades'.

    Args:
        moodle_results_file: Moodle results Excel file.
        esse3_file: Original Esse3 workbook.
        compute_grade_fn: Optional custom function to compute grades.
        output_file: Optional output workbook path.
        duplicate_policy: How to handle multiple attempts per student:
            - "highest": Keep the highest grade.
            - "latest": Keep the grade from the latest attempt.
    """

    if duplicate_policy not in ("highest", "latest"):
        raise ValueError(
            f"Invalid duplicate_policy: {duplicate_policy!r}. "
            "Expected 'highest' or 'latest'."
        )

    moodle_results_file = Path(moodle_results_file)
    esse3_file = Path(esse3_file)

    if output_file is None:
        output_file = esse3_file.with_name(
            f"{esse3_file.stem}_with_grades{esse3_file.suffix}"
        )
    else:
        output_file = Path(output_file)

    shutil.copy2(esse3_file, output_file)

    # Read Moodle results.
    moodle_df = pd.read_excel(moodle_results_file)

    is_italian = "Indirizzo email" in moodle_df.columns

    if is_italian:
        columns_to_drop = [
            "Indirizzo email",
            "Stato",
            "Tempo impiegato",
        ]
        id_column = "Codice identificativo"
        last_name_column = "Cognome"
        completed_column = "Completato"
    else:
        columns_to_drop = [
            "Email address",
            "Status",
            "Duration",
        ]
        id_column = "ID number"
        last_name_column = "Last name"
        completed_column = "Completed"

    # Remove question columns and metadata columns.
    question_columns = [
        column
        for column in moodle_df.columns
        if column.startswith("Q.")
    ]

    moodle_df = moodle_df.drop(
        columns=question_columns + columns_to_drop
    )

    # Remove rows without a student ID.
    moodle_df = moodle_df.dropna(subset=[id_column])

    # Student IDs are matricole.
    moodle_df[id_column] = moodle_df[id_column].astype(int)

    # Compute grades before resolving duplicate attempts.
    if compute_grade_fn is None:
        compute_grade_fn = lambda row: compute_grade_idonid(
            row,
            is_italian=is_italian,
        )

    moodle_df["FinalGrade"] = moodle_df.apply(
        compute_grade_fn,
        axis=1,
    )

    # Resolve multiple attempts per student.
    if moodle_df[id_column].duplicated().any():

        if duplicate_policy == "highest":

            def grade_sort_key(grade):
                if grade is None or pd.isna(grade):
                    return float("-inf")

                # IDONID grading
                if grade == "IDO":
                    return 1

                if grade == "NID":
                    return 0

                if grade == "ASS":
                    return float("-inf")

                # Numeric grading
                try:
                    return float(grade)
                except (ValueError, TypeError):
                    raise ValueError(
                        f"Cannot compare unknown grade: {grade!r}"
                    )

            moodle_df["_grade_sort"] = moodle_df[
                "FinalGrade"
            ].apply(grade_sort_key)

            moodle_df = (
                moodle_df.sort_values(
                    "_grade_sort",
                    ascending=False,
                    kind="stable",
                )
                .drop_duplicates(
                    subset=[id_column],
                    keep="first",
                )
                .drop(columns="_grade_sort")
            )

        elif duplicate_policy == "latest":

            if completed_column not in moodle_df.columns:
                raise ValueError(
                    f"Missing required date column "
                    f"{completed_column!r} for duplicate_policy='latest'."
                )

            moodle_df["_completed_date"] = _parse_completed_dates(
                moodle_df[completed_column],
                is_italian=is_italian,
            )

            # Invalid dates are treated as older than valid dates.
            moodle_df = (
                moodle_df.sort_values(
                    "_completed_date",
                    ascending=False,
                    na_position="last",
                    kind="stable",
                )
                .drop_duplicates(
                    subset=[id_column],
                    keep="first",
                )
                .drop(columns="_completed_date")
            )

    # Open the copied Esse3 workbook.
    workbook = openpyxl.load_workbook(output_file)
    sheet = workbook.active

    # Disable sheet protection.
    sheet.protection.sheet = False

    expected_columns = ["Matricola", "Cognome", "Esito"]
    header_row = None

    for row_index, row in enumerate(
        sheet.iter_rows(values_only=True),
        start=1,
    ):
        if all(column in row for column in expected_columns):
            header_row = row_index
            break

    if header_row is None:
        raise ValueError(
            "Could not find header row containing columns: "
            f"{expected_columns}"
        )

    headers = {
        cell.value: index + 1
        for index, cell in enumerate(sheet[header_row])
    }

    matricola_column = headers["Matricola"]
    cognome_column = headers["Cognome"]
    esito_column = headers["Esito"]

    grade_lookup = (
        moodle_df.set_index(id_column)["FinalGrade"].to_dict()
    )

    surname_lookup = (
        moodle_df.set_index(id_column)[last_name_column].to_dict()
    )

    # Fill the Esse3 workbook.
    for row_index in range(header_row + 1, sheet.max_row + 1):
        matricola_value = sheet.cell(
            row=row_index,
            column=matricola_column,
        ).value

        if matricola_value is None:
            continue

        matricola = int(matricola_value)

        esito_cell = sheet.cell(
            row=row_index,
            column=esito_column,
        )

        cognome_cell = sheet.cell(
            row=row_index,
            column=cognome_column,
        )

        if matricola in grade_lookup:
            grade = grade_lookup[matricola]
            moodle_surname = surname_lookup.get(matricola, "")

            esse3_surname = str(cognome_cell.value or "").strip()
            moodle_surname = str(moodle_surname or "").strip()

            if (
                esse3_surname
                and esse3_surname.lower() != moodle_surname.lower()
            ):
                logger.warning(
                    "Surname mismatch for matricola %s: "
                    "Esse3 has '%s', Moodle has '%s'. "
                    "Skipping grade assignment.",
                    matricola,
                    esse3_surname,
                    moodle_surname,
                )
                continue

            # Do not overwrite an existing Esito.
            if esito_cell.value not in (None, ""):
                logger.error(
                    "Esito already populated for matricola %s "
                    "(current value: %r). Skipping grade assignment.",
                    matricola,
                    esito_cell.value,
                )
                continue

            if grade is None or grade == "ASS":
                esito_cell.value = "ASS"
            else:
                esito_cell.value = grade

        else:
            # No Moodle record for this student.
            if esito_cell.value is None:
                esito_cell.value = "ASS"

    workbook.save(output_file)

    logger.info("Grades written to %s", output_file)

    return output_file
