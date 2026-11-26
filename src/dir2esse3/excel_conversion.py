
import shutil
import subprocess
import tempfile
from pathlib import Path


def convert_excel_file(
    input_file: Path,
    output_file: Path,
) -> Path:
    """Convert an Excel file between .xls and .xlsx using LibreOffice."""

    input_file = Path(input_file)
    output_file = Path(output_file)

    supported_formats = {".xls", ".xlsx"}

    if input_file.suffix.lower() not in supported_formats:
        raise ValueError(f"Unsupported input format: {input_file.suffix}")

    if output_file.suffix.lower() not in supported_formats:
        raise ValueError(f"Unsupported output format: {output_file.suffix}")

    if input_file.resolve() == output_file.resolve():
        raise ValueError("Input and output files must be different")

    if not input_file.is_file():
        raise FileNotFoundError(input_file)

    if not output_file.parent.is_dir():
        raise FileNotFoundError(output_file.parent)

    output_format = output_file.suffix.lower().lstrip(".")

    if output_format == "xlsx":
        conversion_filter = "xlsx"
    else:
        conversion_filter = "xls:MS Excel 97"

    with tempfile.TemporaryDirectory() as temp_dir:
        temp_dir = Path(temp_dir)
        temp_output_dir = temp_dir / "output"
        temp_profile_dir = temp_dir / "profile"

        temp_output_dir.mkdir()

        command = [
            "soffice",
            "--headless",
            f"-env:UserInstallation={temp_profile_dir.as_uri()}",
            "--convert-to",
            conversion_filter,
            "--outdir",
            str(temp_output_dir),
            str(input_file.resolve()),
        ]

        result = subprocess.run(
            command,
            check=False, 
            capture_output=True,
            text=True,
        )

        converted_file = temp_output_dir / (
            input_file.stem + output_file.suffix.lower()
        )

        if result.returncode != 0 or not converted_file.is_file():
            raise RuntimeError(
                "Excel conversion failed.\n"
                f"Command: {' '.join(command)}\n"
                f"stdout: {result.stdout}\n"
                f"stderr: {result.stderr}"
            )

        shutil.move(converted_file, output_file)

    return output_file
