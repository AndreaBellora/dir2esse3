
import argparse
import logging
from pathlib import Path

from dir2esse3.excel_conversion import convert_excel_file
from dir2esse3.processing import insert_grades


logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dir2esse3",
        description="Transfer Moodle grades into Esse3 files.",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="dir2esse3 0.1.0",
    )

    parser.add_argument(
        "--moodle",
        nargs="+",
        type=Path,
        required=True,
        help="Moodle result files, in processing order, space separated",
    )

    parser.add_argument(
        "--esse3",
        nargs="+",
        type=Path,
        required=True,
        help="Esse3 files to process, in processing order, space separated",
    )

    parser.add_argument(
        "--keep-intermediate",
        action="store_true",
        help="Keep intermediate Esse3 files generated during processing",
    )

    return parser


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    parser = build_parser()
    args = parser.parse_args()

    for esse3_file in args.esse3:
        suffix = esse3_file.suffix.lower()

        if suffix not in {".xls", ".xlsx"}:
            logger.error(
                "Unsupported Esse3 file format: %s. "
                "Skipping this file.",
                esse3_file,
            )
            continue

        # The final output is always an .xls file.
        final_output = esse3_file.with_name(
            f"{esse3_file.stem}_with_grades.xls"
        )

        if final_output.exists():
            logger.error(
                "Output file already exists: %s. "
                "Skipping this Esse3 chain.",
                final_output,
            )
            continue

        # Track every generated .xlsx file so that we can
        # remove them only after the final conversion succeeds.
        generated_intermediates = []

        # Convert legacy .xls input to .xlsx if necessary.
        if suffix == ".xls":
            current_esse3 = esse3_file.with_name(
                f"{esse3_file.stem}_converted.xlsx"
            )

            if current_esse3.exists():
                logger.error(
                    "Intermediate file already exists: %s. "
                    "Skipping this Esse3 chain.",
                    current_esse3,
                )
                continue

            convert_excel_file(
                esse3_file,
                current_esse3,
            )

            generated_intermediates.append(current_esse3)

            logger.info(
                "Converted %s to %s",
                esse3_file,
                current_esse3,
            )

        else:
            # .xlsx input can be used directly.
            current_esse3 = esse3_file

        chain_completed = True

        # Apply Moodle files in the requested order.
        for index, moodle_file in enumerate(args.moodle):
            is_last = index == len(args.moodle) - 1

            if is_last:
                # This is the final graded .xlsx, which will
                # subsequently be converted to .xls.
                output_file = esse3_file.with_name(
                    f"{esse3_file.stem}_with_grades.xlsx"
                )
            else:
                output_file = esse3_file.with_name(
                    f"{esse3_file.stem}_with_grades_"
                    f"{moodle_file.stem}.xlsx"
                )

            if output_file.exists():
                logger.error(
                    "Intermediate file already exists: %s. "
                    "Skipping the remaining Moodle files.",
                    output_file,
                )
                chain_completed = False
                break

            current_esse3 = insert_grades(
                moodle_file,
                current_esse3,
                output_file=output_file,
            )

            generated_intermediates.append(current_esse3)

            logger.info(
                "Processed Moodle file %s into %s",
                moodle_file,
                current_esse3,
            )

        if not chain_completed:
            # Keep generated files if processing was interrupted.
            continue

        # Convert the final graded workbook to .xls.
        convert_excel_file(
            current_esse3,
            final_output,
        )

        logger.info(
            "Created final output: %s",
            final_output,
        )

        # Remove generated .xlsx files only after the final
        # .xls conversion has succeeded.
        if not args.keep_intermediate:
            for intermediate in generated_intermediates:
                intermediate.unlink()

            logger.info("Removed intermediate .xlsx files")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
