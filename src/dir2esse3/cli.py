
import argparse
import logging

from pathlib import Path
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
        current_esse3 = esse3_file
        previous_intermediate = None

        for index, moodle_file in enumerate(args.moodle):
            is_last = index == len(args.moodle) - 1

            if is_last:
                output_file = esse3_file.with_name(
                    f"{esse3_file.stem}_with_grades{esse3_file.suffix}"
                )
            else:
                output_file = esse3_file.with_name(
                    f"{esse3_file.stem}_with_grades_{moodle_file.stem}"
                    f"{esse3_file.suffix}"
                )

            if output_file.exists():
                logger.error(
                    "Output file already exists: %s. "
                    "Skipping this Esse3 chain.",
                    output_file,
                )
                break

            current_esse3 = insert_grades(
                moodle_file,
                current_esse3,
                output_file=output_file,
            )

            # The previous intermediate is no longer needed.
            if (
                previous_intermediate is not None
                and not args.keep_intermediate
            ):
                previous_intermediate.unlink()

            if not is_last:
                previous_intermediate = current_esse3

            logger.info(
                "Processed Moodle file %s into %s",
                moodle_file,
                current_esse3,
            )


    return 0


if __name__ == "__main__":
    raise SystemExit(main())
