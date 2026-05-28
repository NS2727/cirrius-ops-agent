#!/usr/bin/env python3
"""Convert HTML, DOCX, PPTX, or XLSX files to PDF.

HTML       → PDF via Chrome headless
DOCX/PPTX/XLSX → PDF via LibreOffice headless

Usage:
    python convert_to_pdf.py <input_file> [--output <path>] [--page-size letter|a4] [--no-header-footer]
    python convert_to_pdf.py --batch <file1> <file2> [...]
    python convert_to_pdf.py --batch /path/to/*.html

Examples:
    python convert_to_pdf.py report.html
    python convert_to_pdf.py document.docx
    python convert_to_pdf.py deck.pptx
    python convert_to_pdf.py spreadsheet.xlsx
    python convert_to_pdf.py report.html --output /tmp/output.pdf
    python convert_to_pdf.py --batch plan.docx timeline.xlsx gantt.html
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CHROME_PATHS = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Google Chrome Canary.app/Contents/MacOS/Google Chrome Canary",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
]

SOFFICE_PATHS = [
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    shutil.which("soffice") or "",
    "/opt/homebrew/bin/soffice",
    "/usr/local/bin/soffice",
]


def find_binary(paths):
    """Return the first valid executable path from paths, or None if none found."""
    for p in paths:
        if p and os.path.isfile(p):
            return p
    return None


def html_to_pdf(input_path, output_path, page_size="letter", no_header_footer=False):
    """Convert an HTML file to PDF using Chrome headless and write to output_path."""
    chrome = find_binary(CHROME_PATHS)
    if not chrome:
        print("ERROR: Google Chrome not found. Install Chrome to convert HTML to PDF.", file=sys.stderr)
        sys.exit(1)

    cmd = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={output_path}",
    ]

    if no_header_footer:
        cmd.append("--print-to-pdf-no-header")

    input_uri = Path(input_path).resolve().as_uri()
    cmd.append(input_uri)

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if not os.path.isfile(output_path):
        print(f"ERROR: Chrome failed to generate PDF.\nstderr: {result.stderr}", file=sys.stderr)
        sys.exit(1)

    return output_path


def office_to_pdf(input_path, output_path):
    """Convert a DOCX, PPTX, or XLSX file to PDF using LibreOffice headless."""
    soffice = find_binary(SOFFICE_PATHS)
    if not soffice:
        print(
            "ERROR: LibreOffice not found. Install via: brew install --cask libreoffice",
            file=sys.stderr,
        )
        sys.exit(1)

    tmpdir = tempfile.mkdtemp(prefix="pdf_convert_")
    try:
        user_install = os.path.join(tmpdir, "user")
        os.makedirs(user_install, exist_ok=True)

        cmd = [
            soffice,
            "--headless",
            f"-env:UserInstallation=file://{user_install}",
            "--convert-to", "pdf",
            "--outdir", tmpdir,
            str(Path(input_path).resolve()),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        stem = Path(input_path).stem
        tmp_pdf = os.path.join(tmpdir, f"{stem}.pdf")

        if not os.path.isfile(tmp_pdf):
            print(f"ERROR: LibreOffice failed to generate PDF.\nstdout: {result.stdout}\nstderr: {result.stderr}", file=sys.stderr)
            sys.exit(1)

        shutil.move(tmp_pdf, output_path)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    return output_path


SUPPORTED_EXTENSIONS = (".html", ".htm", ".docx", ".pptx", ".xlsx")


def convert_single(input_path, output_path, page_size="letter", no_header_footer=False):
    """Dispatch a single file to the appropriate converter and print the output path."""
    ext = Path(input_path).suffix.lower()
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    if ext in (".html", ".htm"):
        html_to_pdf(input_path, output_path, page_size, no_header_footer)
    elif ext in (".docx", ".pptx", ".xlsx"):
        office_to_pdf(input_path, output_path)

    size_kb = os.path.getsize(output_path) / 1024
    print(f"PDF generated: {output_path} ({size_kb:.1f} KB)")
    return output_path


def main():
    """Parse CLI arguments and convert one or more files to PDF."""
    parser = argparse.ArgumentParser(description="Convert HTML, DOCX, PPTX, or XLSX to PDF")
    parser.add_argument("input", nargs="+", help="Input file(s) (.html, .htm, .docx, .pptx, .xlsx)")
    parser.add_argument("--output", "-o", help="Output PDF path (single file mode only)")
    parser.add_argument("--page-size", choices=["letter", "a4"], default="letter", help="Page size (default: letter)")
    parser.add_argument("--no-header-footer", action="store_true", help="Suppress page header and footer")
    parser.add_argument("--no-margins", action="store_true", help="Deprecated alias for --no-header-footer")
    parser.add_argument("--batch", action="store_true", help="Convert multiple files; each produces its own PDF")
    args = parser.parse_args()
    if args.no_margins:
        args.no_header_footer = True

    input_paths = [os.path.abspath(p) for p in args.input]

    # Validate all inputs
    for ip in input_paths:
        if not os.path.isfile(ip):
            print(f"ERROR: Input file not found: {ip}", file=sys.stderr)
            sys.exit(1)
        ext = Path(ip).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            print(f"ERROR: Unsupported file type '{ext}' for {ip}. Supported: {', '.join(SUPPORTED_EXTENSIONS)}", file=sys.stderr)
            sys.exit(1)

    if len(input_paths) == 1 and not args.batch:
        # Single file mode
        input_path = input_paths[0]
        output_path = os.path.abspath(args.output) if args.output else str(Path(input_path).with_suffix(".pdf"))
        convert_single(input_path, output_path, args.page_size, args.no_header_footer)
    else:
        # Batch mode
        if args.output:
            print("WARNING: --output ignored in batch mode; each file gets its own PDF.", file=sys.stderr)

        results = []
        for input_path in input_paths:
            output_path = str(Path(input_path).with_suffix(".pdf"))
            convert_single(input_path, output_path, args.page_size, args.no_header_footer)
            results.append(output_path)

        print(f"\nBatch complete: {len(results)} files converted.")


if __name__ == "__main__":
    main()
