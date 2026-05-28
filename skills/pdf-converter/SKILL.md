---
name: pdf-converter
description: Convert HTML, DOCX, PPTX, and XLSX files to PDF. Use when generating PDFs from any source, converting deliverables to PDF format, or when a skill needs PDF output.
internal: true
---

# PDF Converter

Convert files to PDF using local rendering engines. No external services or API calls required.

> **Tier:** Utility/Internal — this skill is invoked by other skills (meeting-insights, pre-read, weekly-status-report), not directly by users.

## Supported Conversions

| Input | Engine | Notes |
|-------|--------|-------|
| `.html` / `.htm` | Chrome headless | Full CSS/SVG support, @page rules, print media queries |
| `.docx` | LibreOffice headless | Preserves formatting, tables, images, headers/footers |
| `.pptx` | LibreOffice headless | Slides rendered as pages, preserves layouts and graphics |
| `.xlsx` | LibreOffice headless | Spreadsheet rendered to print area, preserves formatting |

## Prerequisites

- **Google Chrome** — required for HTML → PDF conversion
  - macOS: Install from [google.com/chrome](https://www.google.com/chrome/)
  - Must be at `/Applications/Google Chrome.app/` (macOS default)
- **LibreOffice** — required for DOCX/PPTX/XLSX → PDF conversion
  - macOS: `brew install --cask libreoffice`
- **pypdf** — required for PDF merging
  - `pip3 install pypdf`

## Usage

```bash
python scripts/convert_to_pdf.py <input_file> [--output <path>] [--page-size letter|a4] [--no-header-footer]
```

### Examples

```bash
# HTML to PDF (output: report.pdf in same directory)
python scripts/convert_to_pdf.py /path/to/report.html

# DOCX to PDF
python scripts/convert_to_pdf.py /path/to/document.docx

# PPTX to PDF
python scripts/convert_to_pdf.py /path/to/deck.pptx

# XLSX to PDF
python scripts/convert_to_pdf.py /path/to/spreadsheet.xlsx

# Custom output path
python scripts/convert_to_pdf.py report.html --output {{paths.output_dir}}/final.pdf

# A4 page size
python scripts/convert_to_pdf.py report.html --page-size a4
```

### Script Location

Scripts are located relative to this skill directory:
- `scripts/convert_to_pdf.py` — single/batch file conversion
- `scripts/merge_pdfs.py` — merge multiple PDFs into one

## Merge Multiple PDFs

Combine multiple PDF files into a single document. Files are merged in the order provided.

```bash
python scripts/merge_pdfs.py <file1.pdf> <file2.pdf> [...] --output <merged.pdf>
```

### Examples

```bash
# Merge 3 delivery artifacts into one package
python scripts/merge_pdfs.py plan.pdf timeline.pdf gantt.pdf --output "Delivery Package.pdf"

# Merge all PDFs in a directory
python scripts/merge_pdfs.py /tmp/*.pdf -o /tmp/combined.pdf
```

**Requires:** `pypdf` (`pip3 install pypdf`)

---

## Batch Conversion

Convert multiple files in a single call. Each file produces its own PDF in the same directory.

```bash
python scripts/convert_to_pdf.py --batch <file1> <file2> [...]
```

### Examples

```bash
# Convert all artifacts from a delivery
python scripts/convert_to_pdf.py --batch plan.docx timeline.xlsx deck.pptx

# Convert all HTML files in a directory
python scripts/convert_to_pdf.py --batch {{paths.output_dir}}/*.html

# Mix formats
python scripts/convert_to_pdf.py --batch report.html data.xlsx slides.pptx memo.docx
```

---

## Upload to Google Drive

After generating a PDF, upload it to a specific Drive folder using the Google Workspace MCP tool. This is done by the agent (not a standalone script) since it requires the MCP connection.

### Procedure

1. Convert the file to PDF using `convert_to_pdf.py`
2. Upload via MCP:

```
mcp__google-workspace__create_drive_file(
    user_google_email = "{{user.email}}",
    file_name = "Artifact Name.pdf",
    folder_id = "<target_folder_id>",
    mime_type = "application/pdf",
    fileUrl = "file:///path/to/generated.pdf"
)
```

**Note:** Always look up the correct folder ID before uploading. Use `search_drive_files` or `list_drive_items` to find the target folder. Folder IDs are stored in engagement configs at `{vault_root}/20_Projects/Engagements/{slug}.json`.

---

## Integration with Other Skills

This skill provides PDF output capability for any workflow:

- **After pre-read HTML generation:** Convert the output HTML to PDF for email attachment
- **After weekly-status-report:** Convert dashboard HTML to archival PDF
- **After docx creation/editing:** Convert DOCX to PDF for client delivery or visual inspection
- **Standalone:** Convert any HTML or DOCX file on demand

### Example: Convert a pre-read to PDF

```bash
# After pre-read skill generates the HTML:
python scripts/convert_to_pdf.py "{{paths.output_dir}}/Client - Pre-Read - 2026.04.08.html"
# → Client - Pre-Read - 2026.04.08.pdf in same directory
```

## Requirements

- **Chrome** (HTML → PDF): Google Chrome must be installed at `/Applications/Google Chrome.app/`
- **LibreOffice** (DOCX → PDF): Install via `brew install --cask libreoffice`

## Troubleshooting

| Issue | Fix |
|-------|-----|
| Chrome not found | Install Google Chrome from https://www.google.com/chrome/ |
| LibreOffice not found | Run `brew install --cask libreoffice` |
| PDF is blank | Check that the HTML file opens correctly in a browser first |
| DOCX formatting lost | LibreOffice rendering may differ from Word — check fonts are available on the system |
| Chrome GPU errors in stderr | Cosmetic — ignore. PDF still generates correctly in headless mode |
