#!/usr/bin/env python3
"""Merge multiple PDF files into a single PDF.

Usage:
    python merge_pdfs.py <file1.pdf> <file2.pdf> [...] --output <merged.pdf>
    python merge_pdfs.py <file1.pdf> <file2.pdf> [...] -o <merged.pdf>

Examples:
    python merge_pdfs.py plan.pdf timeline.pdf gantt.pdf --output "GDI Delivery Package.pdf"
    python merge_pdfs.py /tmp/*.pdf -o /tmp/combined.pdf

Files are merged in the order provided.
"""

import argparse
import os
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter


def merge_pdfs(input_paths, output_path):
    writer = PdfWriter()

    for path in input_paths:
        if not os.path.isfile(path):
            print(f"ERROR: File not found: {path}", file=sys.stderr)
            sys.exit(1)

        try:
            reader = PdfReader(path)
        except Exception as e:
            print(f"ERROR: Could not read {path}: {e}", file=sys.stderr)
            sys.exit(1)

        page_count = len(reader.pages)
        for page in reader.pages:
            writer.add_page(page)

        print(f"  + {Path(path).name} ({page_count} pages)")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    with open(output_path, "wb") as f:
        writer.write(f)

    total_pages = len(writer.pages)
    size_kb = os.path.getsize(output_path) / 1024
    print(f"\nMerged {len(input_paths)} files ({total_pages} pages) → {output_path} ({size_kb:.1f} KB)")


def main():
    parser = argparse.ArgumentParser(description="Merge multiple PDFs into one")
    parser.add_argument("inputs", nargs="+", help="PDF files to merge (in order)")
    parser.add_argument("--output", "-o", required=True, help="Output merged PDF path")
    args = parser.parse_args()

    input_paths = [os.path.abspath(p) for p in args.inputs]
    output_path = os.path.abspath(args.output)

    if len(input_paths) < 2:
        print("ERROR: At least 2 PDF files required for merge.", file=sys.stderr)
        sys.exit(1)

    for path in input_paths:
        if not path.lower().endswith(".pdf"):
            print(f"ERROR: Not a PDF file: {path}", file=sys.stderr)
            sys.exit(1)

    merge_pdfs(input_paths, output_path)


if __name__ == "__main__":
    main()
