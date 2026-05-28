# HTML Generation Patterns for Cirrius Doc Generator

## Architecture

The doc generator uses a single-step approach:
1. Author content as HTML with inline CSS specifying Cirrius fonts, colors, and logo
2. Import via `import_to_google_doc` with `source_format="html"`
3. Google Drive converts to a fully editable, branded Google Doc

No post-import formatting is needed. All branding is baked into the HTML.

---

## HTML Template

Every document follows this structure:

```html
<html>
<head>
<style>
body { font-family: Alike, serif; font-size: 11pt; color: #000000; }
h1 { font-family: Montserrat, sans-serif; font-weight: 700; font-size: 16pt; color: #4b494a; }
h2 { font-family: Montserrat, sans-serif; font-weight: 700; font-size: 12pt; color: #4b494a; }
table { border-collapse: collapse; width: 100%; font-family: Alike, serif; font-size: 10pt; }
th { font-family: Montserrat, sans-serif; font-weight: 700; font-size: 10pt; text-align: left; padding: 4pt; border: 1px solid #cccccc; background-color: #f5f5f5; }
td { padding: 4pt; border: 1px solid #cccccc; }
ul { font-family: Alike, serif; font-size: 11pt; }
li { margin-bottom: 2pt; }
hr { border: none; border-top: 3px solid #f68c1f; margin: 16pt 0; }
</style>
</head>
<body>

<!-- BRANDED HEADER -->
<table style="width: 100%; border: none; margin-bottom: 4pt;">
<tr style="border: none;">
<td style="border: none; width: 200px; vertical-align: middle;">
<img src="data:image/png;base64,{LOGO_B64}" width="180" />
</td>
<td style="border: none; text-align: right; vertical-align: middle; font-family: Montserrat, sans-serif; font-weight: 700; font-size: 20pt; color: #4b494a;">
{DOCUMENT TITLE}
</td>
</tr>
</table>
<hr />

<!-- DOCUMENT BODY -->
{content goes here}

</body>
</html>
```

### Generating the logo base64

Before building HTML, encode the logo:

```bash
LOGO_B64=$(base64 -i "{skill_dir}/references/logos/cirrius-logo-primary-horizontal.png" | tr -d '\n')
```

Insert the result into the `<img src="data:image/png;base64,{LOGO_B64}"` tag.

---

## Content Block Patterns

### Section heading (H1)

```html
<h1>Section title here</h1>
```

Result: Montserrat Bold, 16pt, Dark Grey #4b494a

### Subsection heading (H2)

```html
<h2>Subsection title here</h2>
```

Result: Montserrat Bold, 12pt, Dark Grey #4b494a

### Bold label with value

```html
<p><b>Lead:</b> [USER_NAME]</p>
```

Result: "Lead:" in bold Alike, "[USER_NAME]" in normal Alike

### Body paragraph

```html
<p>Regular paragraph text here.</p>
```

Result: Alike Regular, 11pt, Black

### Bullet list

```html
<p><b>Discussion:</b></p>
<ul>
<li>First discussion point</li>
<li>Second discussion point</li>
<li>Third discussion point</li>
</ul>
```

Result: Bold label followed by native bullet list in Alike

### Table with header row

```html
<table>
<tr><th>Column 1</th><th>Column 2</th><th>Column 3</th></tr>
<tr><td>Data 1</td><td>Data 2</td><td>Data 3</td></tr>
<tr><td>Data 4</td><td>Data 5</td><td>Data 6</td></tr>
</table>
```

Result: Native Google Docs table. Header row in Montserrat Bold 10pt with grey background. Data rows in Alike 10pt.

### Section separator

```html
<hr />
```

Result: 3px orange (#f68c1f) horizontal rule

### Spacing between label and list

Always put the bold label in its own `<p>` tag before a `<ul>`:

```html
<p><b>Action items:</b></p>
<ul>
<li>(Ryan) -</li>
<li>(Allie) -</li>
</ul>
```

Do NOT put the label and list in the same element. This ensures proper spacing.

---

## Import Call

```
import_to_google_doc(
    user_google_email = USER_EMAIL,
    file_name         = "Cirrius - {Document Title}",
    content           = "{complete_html_string}",
    source_format     = "html"
)
```

If the HTML is very large (>50KB), write it to a temp file first and use `file_path` instead of `content`:

```bash
echo "{html}" > /Users/timharting/temp_doc.html
```

```
import_to_google_doc(
    user_google_email = USER_EMAIL,
    file_name         = "Cirrius - {Document Title}",
    file_path         = "/Users/timharting/temp_doc.html",
    source_format     = "html"
)
```

---

## What Google Preserves from HTML Import

| HTML Feature | Preserved? | Notes |
|---|---|---|
| font-family (Montserrat, Alike) | Yes | Fully preserved |
| font-size | Yes | Exact pt sizes preserved |
| font-weight: 700 | Yes | Bold preserved |
| color (#4b494a) | Yes | Text color preserved |
| `<h1>`, `<h2>` tags | Yes | Mapped to Heading 1, Heading 2 |
| `<b>` bold tags | Yes | Inline bold preserved |
| `<ul><li>` lists | Yes | Native bullet lists |
| `<table>` with `<th>`/`<td>` | Yes | Native Google Docs tables |
| `<hr>` | Yes | Horizontal rule (color from CSS) |
| `<img>` with base64 src | Yes | Image embedded in doc |
| background-color on `<th>` | Yes | Header row shading |
| border styles | Yes | Table borders preserved |
| All content | Editable | Not an image - real Google Doc |

---

## PDF Export

```
export_doc_to_pdf(
    user_google_email = USER_EMAIL,
    document_id       = DOCUMENT_ID,
    pdf_filename      = "Cirrius - {Title}.pdf"
)
```
