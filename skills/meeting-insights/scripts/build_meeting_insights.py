#!/usr/bin/env python3
"""
build_meeting_insights.py
Builds a Meeting Insights DOCX from a JSON content file and the skill template.

Usage:
    python3 build_meeting_insights.py <content.json> <output.docx> [--template <path>]
"""

import argparse
import html
import json
import os
import re
import sys
import subprocess
import zipfile
from xml.etree import ElementTree as ET

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_TEMPLATE = os.path.join(SKILL_DIR, 'assets', 'meeting-insights-template.docx')

TYPE_COLORS = {
    'Risk':       'C0392B',
    'Assumption': '1F5FA6',
    'Issue':      '7B2D8B',
    'Decision':   '1A7A4A',
    'Dependency': 'B05000',
}


def x(s):
    """XML-escape a string. Always call this on user content before injecting into XML."""
    return html.escape(str(s), quote=False)


def ai_row(num, desc, owner, due, status='Open'):
    """Reference-style action item row (5 cells)."""
    return (
        f'<w:tr><w:trPr><w:trHeight w:val="400"/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="400" w:type="dxa"/>'
        f'<w:shd w:val="clear" w:color="auto" w:fill="F5F5F5"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(num)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="4560" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(desc)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="2000" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(owner)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="1400" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(due)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="1000" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:b/><w:color w:val="B05000"/><w:sz w:val="18"/></w:rPr><w:t>{x(status)}</w:t></w:r></w:p></w:tc>'
        f'</w:tr>'
    )


def raidd_row(rtype, desc, owner, date):
    """Reference-style RAIDD row (4 cells)."""
    color = TYPE_COLORS.get(rtype, '444444')
    return (
        f'<w:tr><w:trPr><w:trHeight w:val="400"/></w:trPr>'
        f'<w:tc><w:tcPr><w:tcW w:w="1440" w:type="dxa"/>'
        f'<w:shd w:val="clear" w:color="auto" w:fill="EEF0F7"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/><w:jc w:val="center"/></w:pPr>'
        f'<w:r><w:rPr><w:b/><w:color w:val="{color}"/><w:sz w:val="18"/></w:rPr><w:t>{x(rtype)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="5360" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(desc)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="1800" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(owner)}</w:t></w:r></w:p></w:tc>'
        f'<w:tc><w:tcPr><w:tcW w:w="1400" w:type="dxa"/></w:tcPr>'
        f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/><w:sz w:val="18"/></w:rPr><w:t>{x(date)}</w:t></w:r></w:p></w:tc>'
        f'</w:tr>'
    )


def bullet_para(text, num_id='2'):
    """ListParagraph bullet paragraph for open questions."""
    return (
        f'<w:p><w:pPr><w:pStyle w:val="ListParagraph"/>'
        f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{num_id}"/></w:numPr>'
        f'<w:spacing w:before="40" w:after="40"/></w:pPr>'
        f'<w:r><w:rPr><w:color w:val="444444"/></w:rPr><w:t>{x(text)}</w:t></w:r></w:p>'
    )


def recordings_section(rec_rid, tran_rid):
    def labeled_row(label, rid, link_text):
        return (
            f'<w:tr>'
            f'<w:tc><w:tcPr><w:tcW w:w="1800" w:type="dxa"/>'
            f'<w:shd w:val="clear" w:color="auto" w:fill="EEF0F7"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:color w:val="888888"/><w:sz w:val="16"/></w:rPr>'
            f'<w:t>{label}</w:t></w:r></w:p></w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="7560" w:type="dxa"/></w:tcPr>'
            f'<w:p><w:pPr><w:spacing w:after="0"/></w:pPr>'
            f'<w:hyperlink r:id="{rid}" w:history="1">'
            f'<w:r><w:rPr><w:color w:val="1f2c70"/><w:sz w:val="18"/><w:u w:val="single"/></w:rPr>'
            f'<w:t>{x(link_text)}</w:t></w:r>'
            f'</w:hyperlink></w:p></w:tc>'
            f'</w:tr>'
        )

    return (
        f'<w:p><w:pPr><w:pStyle w:val="Heading1"/><w:spacing w:before="240" w:after="60"/></w:pPr>'
        f'<w:r><w:t>7. Meeting Resources</w:t></w:r></w:p>'
        f'<w:tbl>'
        f'<w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        f'<w:left w:val="none"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        f'<w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
        f'<w:insideV w:val="none"/>'
        f'</w:tblBorders>'
        f'<w:tblCellMar><w:top w:w="80" w:type="dxa"/><w:left w:w="120" w:type="dxa"/>'
        f'<w:bottom w:w="80" w:type="dxa"/><w:right w:w="120" w:type="dxa"/></w:tblCellMar>'
        f'</w:tblPr>'
        f'{labeled_row("RECORDING", rec_rid, "Google Drive — View Recording")}'
        f'{labeled_row("TRANSCRIPT", tran_rid, "Google Drive — View Transcript & Notes")}'
        f'</w:tbl>'
    )


def build(content_path, output_path, template_path=None):
    with open(content_path) as f:
        try:
            c = json.load(f)
        except json.JSONDecodeError as e:
            print(f"ERROR: Invalid JSON in {content_path}: {e}", file=sys.stderr)
            sys.exit(1)

    if template_path is None:
        template_path = DEFAULT_TEMPLATE

    entries = {}
    with zipfile.ZipFile(template_path, 'r') as z:
        for name in z.namelist():
            entries[name] = z.read(name)

    xml      = entries['word/document.xml'].decode('utf-8')
    rels_xml = entries['word/_rels/document.xml.rels'].decode('utf-8')
    footer   = entries['word/footer1.xml'].decode('utf-8')

    # ── Header fields ──────────────────────────────────────────────────────────
    xml = xml.replace('GDI \u00b7 Salesforce Implementation', x(c['subheading']), 1)
    xml = xml.replace('Meeting name or series name', x(c['meeting_name']), 1)
    xml = xml.replace('Day, Month DD, YYYY \u00b7 HH:MM TZ', x(c['datetime']), 1)
    xml = xml.replace('Name (Role), Name (Role), \u2026', x(c['attendees']), 1)
    xml = xml.replace('Name, Cirrius Solutions', x(c['facilitated_by']), 1)
    xml = xml.replace('Prior meeting or document this follows from', x(c['reference']), 1)

    # ── Summary (replace first placeholder, remove second) ─────────────────────
    xml = xml.replace(
        'What was accomplished in this meeting? What shifted, what was confirmed, what moved forward?',
        x(c['summary']), 1)
    xml = xml.replace(
        'Provide a 2\u20134 sentence narrative summary of the meeting. Focus on outcomes, not process.',
        '', 1)

    # ── Decisions (max 2 supported by template) ────────────────────────────────
    for i, decision in enumerate(c.get('decisions', [])[:2]):
        xml = xml.replace(f'2.{i+1}  Decision placeholder',
                          x(f'2.{i+1}  {decision["title"]}'), 1)
        xml = xml.replace('Describe the decision and the context behind it.',
                          x(decision['body']), 1)
        xml = xml.replace('Name / Role', x(decision['owner']), 1)

    # ── Action Items table body ────────────────────────────────────────────────
    ai_hdr = xml.find('>Action Item<')
    ai_hdr_end = xml.find('</w:tr>', ai_hdr) + len('</w:tr>')
    ai_tbl_end = xml.find('</w:tbl>', ai_hdr_end)
    ai_xml = ''.join(ai_row(a['num'], a['desc'], a['owner'], a['due'])
                     for a in c.get('action_items', []))
    xml = xml[:ai_hdr_end] + ai_xml + '</w:tbl>' + xml[ai_tbl_end + len('</w:tbl>'):]

    # ── RAIDD table body ───────────────────────────────────────────────────────
    raidd_hdr = xml.find('>Log Date<')
    raidd_hdr_end = xml.find('</w:tr>', raidd_hdr) + len('</w:tr>')
    raidd_tbl_end = xml.find('</w:tbl>', raidd_hdr_end)
    raidd_xml = ''.join(raidd_row(r['type'], r['desc'], r['owner'], r['date'])
                        for r in c.get('raidd', []))
    xml = xml[:raidd_hdr_end] + raidd_xml + '</w:tbl>' + xml[raidd_tbl_end + len('</w:tbl>'):]

    # ── Open Questions ─────────────────────────────────────────────────────────
    OQ_PLACEHOLDER = 'Open question or parked item \u2014 Owner: Name'
    questions = c.get('open_questions', [])
    # Replace the 3 template placeholders
    for i in range(3):
        replacement = x(questions[i]) if i < len(questions) else ''
        xml = xml.replace(OQ_PLACEHOLDER, replacement, 1)
    # Insert any additional questions as new bullet paragraphs
    for q in questions[3:]:
        last_q_escaped = x(questions[2])
        ins = xml.find(last_q_escaped)
        para_end = xml.find('</w:p>', ins) + len('</w:p>')
        xml = xml[:para_end] + bullet_para(q) + xml[para_end:]

    # ── Next Meeting ───────────────────────────────────────────────────────────
    # First 'Day, Month DD...' was already consumed by header; replace remaining occurrence
    xml = xml.replace('Day, Month DD, YYYY \u00b7 HH:MM TZ', x(c['next_datetime']), 1)
    xml = xml.replace('https://meet.google.com/...', x(c['next_link']), 1)
    xml = xml.replace('What is the primary objective of the next call?', x(c['next_focus']), 1)

    # ── Footer ────────────────────────────────────────────────────────────────
    footer_text = f"{c['subheading']}  |  Cirrius Solutions, Inc."
    footer = footer.replace('GDI \u00b7 Salesforce Implementation  |  Cirrius Solutions, Inc.',
                            x(footer_text), 1)

    # ── Meeting Recordings section ─────────────────────────────────────────────
    existing_ids = re.findall(r'Id="rId(\d+)"', rels_xml)
    next_id = max(int(i) for i in existing_ids) + 1 if existing_ids else 100
    rec_rid  = f'rId{next_id}'
    tran_rid = f'rId{next_id + 1}'

    rel_type = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink'
    rels_xml = rels_xml.replace(
        '</Relationships>',
        f'<Relationship Id="{rec_rid}" Type="{rel_type}" Target="{c["recording_url"]}" TargetMode="External"/>\n'
        f'<Relationship Id="{tran_rid}" Type="{rel_type}" Target="{c["transcript_url"]}" TargetMode="External"/>\n'
        '</Relationships>'
    )
    xml = xml.replace('</w:body>', recordings_section(rec_rid, tran_rid) + '</w:body>', 1)

    # ── Strip italics and normalize gray (template artifacts) ──────────────────
    xml = re.sub(r'<w:i/>', '', xml)
    xml = re.sub(r'<w:iCs/>', '', xml)
    xml = xml.replace('w:val="999999"', 'w:val="444444"')

    # ── Validate XML ──────────────────────────────────────────────────────────
    try:
        ET.fromstring(xml)
    except ET.ParseError as e:
        raise RuntimeError(f'XML validation failed: {e}') from e

    # ── Write output ──────────────────────────────────────────────────────────
    entries['word/document.xml']          = xml.encode('utf-8')
    entries['word/_rels/document.xml.rels'] = rels_xml.encode('utf-8')
    entries['word/footer1.xml']           = footer.encode('utf-8')

    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)

    # ── Strip macOS quarantine ─────────────────────────────────────────────────
    subprocess.run(['xattr', '-d', 'com.apple.quarantine', output_path], capture_output=True)

    print(f'✓ {output_path}  ({os.path.getsize(output_path):,} bytes)')


def main():
    parser = argparse.ArgumentParser(
        description='Build a Meeting Insights DOCX from a JSON content file.')
    parser.add_argument('content',    help='Path to content JSON file')
    parser.add_argument('output',     help='Output .docx path')
    parser.add_argument('--template', help='Override template path', default=None)
    args = parser.parse_args()
    build(args.content, args.output, args.template)


if __name__ == '__main__':
    main()
