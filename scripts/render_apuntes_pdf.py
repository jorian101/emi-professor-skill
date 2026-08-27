#!/usr/bin/env python3
"""
Convierte apuntes.md → apuntes.pdf en workspaces/<slug>/
Uso: python scripts/render_apuntes_pdf.py --workspace workspaces/<slug> [--input apuntes.md] [--output apuntes.pdf]
Requiere: reportlab (pip install reportlab)
"""
import argparse, pathlib, re

def md_to_pdf(md_path: pathlib.Path, pdf_path: pathlib.Path):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.enums import TA_LEFT
    except ImportError:
        print("⛔ reportlab no instalado: pip install reportlab" ); raise

    text = md_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('Title2', parent=styles['Title'], fontSize=16, leading=18, spaceAfter=6)
    h1 = ParagraphStyle('H1', parent=styles['Heading1'], fontSize=14, leading=16, textColor=colors.HexColor("#0b3d91"), spaceBefore=10, spaceAfter=4)
    h2 = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=12, leading=14, textColor=colors.HexColor("#222222"), spaceBefore=8, spaceAfter=4)
    h3 = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=10, leading=12, textColor=colors.HexColor("#333333"), spaceBefore=6, spaceAfter=2)
    normal = ParagraphStyle('Normal2', parent=styles['Normal'], fontSize=9, leading=11, spaceAfter=3)
    small = ParagraphStyle('Small', parent=styles['Normal'], fontSize=7.5, leading=9, textColor=colors.HexColor("#555555"), spaceAfter=2)
    mono = ParagraphStyle('Mono', parent=styles['Code'], fontSize=7, leading=8, textColor=colors.HexColor("#333333"))

    def esc(s): return s.replace("&","&").replace("<","<").replace(">",">")
    def md_inline(s):
        s = esc(s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
        s = re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)
        return s

    story = []
    story.append(Paragraph("Apuntes EMI", title_style))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#0b3d91")))
    story.append(Spacer(1, 4*mm))

    in_table = False
    table_rows = []

    def flush_table():
        nonlocal table_rows, in_table
        if table_rows:
            t = Table(table_rows, colWidths=[55*mm, 15*mm, 55*mm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#eaf0fa")),
                ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor("#0b3d91")),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 7),
                ('GRID', (0,0), (-1,-1), 0.3, colors.HexColor("#cccccc")),
                ('VALIGN', (0,0), (-1,-1), 'TOP'),
                ('LEFTPADDING', (0,0), (-1,-1), 3),
                ('RIGHTPADDING', (0,0), (-1,-1), 3),
                ('BOTTOMPADDING', (0,0), (-1,-1), 3),
            ]))
            story.append(t)
            story.append(Spacer(1, 2*mm))
            table_rows = []
            in_table = False

    for raw in lines:
        line = raw.rstrip()
        if not line:
            if in_table:
                flush_table()
            story.append(Spacer(1, 1*mm))
            continue
        if line.startswith("# "):
            if in_table: flush_table()
            story.append(Paragraph(md_inline(line[2:].strip()), title_style))
        elif line.startswith("## "):
            if in_table: flush_table()
            story.append(Paragraph(md_inline(line[3:].strip()), h1))
            story.append(HRFlowable(width="100%", thickness=0.3, color=colors.HexColor("#dddddd")))
        elif line.startswith("### "):
            if in_table: flush_table()
            story.append(Paragraph(md_inline(line[4:].strip()), h2))
        elif line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.match(r"^[-:]+$", c) for c in cells):
                continue
            cells = [Paragraph(md_inline(c), small) for c in cells]
            if not in_table:
                in_table = True
            table_rows.append(cells)
        elif line.startswith("- "):
            if in_table: flush_table()
            story.append(Paragraph(f"• {md_inline(line[2:])}", normal))
        elif line.startswith(">"):
            if in_table: flush_table()
            story.append(Paragraph(f"<i>{md_inline(line[1:].strip())}</i>", small))
        elif line.startswith("---"):
            if in_table: flush_table()
            story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#cccccc")))
            story.append(Spacer(1, 2*mm))
        else:
            if in_table: flush_table()
            story.append(Paragraph(md_inline(line), normal if not line.startswith("**") else small))

    if in_table:
        flush_table()

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, leftMargin=15*mm, rightMargin=15*mm, topMargin=12*mm, bottomMargin=12*mm, title="Apuntes EMI", author="emi-professor-skill")
    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#888888"))
        canvas.drawString(15*mm, 10*mm, "emi-professor-skill — apuntes ordenados por clase — provenance 🟢 verificado / 🟡 inferido")
        canvas.drawRightString(210*mm - 15*mm, 10*mm, f"Pág. {doc.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"[render_apuntes_pdf] {md_path} → {pdf_path}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--workspace", required=True)
    p.add_argument("--input", default=None, help="ruta md (default workspaces/<slug>/apuntes.md)")
    p.add_argument("--output", default=None, help="ruta pdf (default workspaces/<slug>/apuntes.pdf)")
    args = p.parse_args()
    ws = pathlib.Path(args.workspace)
    md = pathlib.Path(args.input) if args.input else ws / "apuntes.md"
    pdf = pathlib.Path(args.output) if args.output else ws / "apuntes.pdf"
    if not md.exists():
        print(f"⛔ no existe {md} — genera primero con render_apuntes_md.py")
        raise SystemExit(1)
    md_to_pdf(md, pdf)