from .storage import stamp, atomic_json

def export(rows, folder, title, partial=False, prefix='Transcript'):
    from docx import Document
    from docx.shared import Inches, Pt
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d=Document(); sec=d.sections[0]; sec.top_margin=sec.bottom_margin=Inches(.85); sec.left_margin=sec.right_margin=Inches(.9)
    normal=d.styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(12); normal.paragraph_format.space_after=Pt(7)
    normal.paragraph_format.line_spacing=1.15
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(title).bold=True
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Transcript — '+('PARTIAL / IN PROGRESS' if partial else 'Automated draft')).bold=True
    d.add_paragraph('Review required: automatic English rendering, speaker IDs and voice estimates are not verified. Twi and overlapping speech may be omitted or mistranslated. Review against the audio. Speaker IDs are model-generated, not participant numbers.')
    lines=[title,'Transcript — '+('PARTIAL' if partial else 'Automated draft'),'Review required: compare with source audio.']
    for r in rows:
        ts=f'[TIMESTAMP: {stamp(r["start"])} – {stamp(r["end"])}]'
        label=r.get('voice_label') or 'Speaker (voice uncertain)'; sid=r.get('speaker') or 'Unknown'
        text=(r.get('english') or '[Speech not reliably transcribed]').strip(); notes=(r.get('notes') or '').strip()
        p=d.add_paragraph(); p.paragraph_format.keep_with_next=True; p.add_run(ts).bold=True
        p=d.add_paragraph(); p.add_run(f'{label} ({sid}): ').bold=True; p.add_run(text)
        if notes: d.add_paragraph('['+notes+']').runs[0].italic=True
        lines.extend(['',ts,f'{label} ({sid}): {text}',f'[{notes}]' if notes else ''])
    p=sec.footer.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('Page '); field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); p._p.append(field)
    d.save(folder/(prefix+'.docx')); (folder/(prefix+'.txt')).write_text('\n'.join(lines),encoding='utf-8'); atomic_json(folder/(prefix+'.json'),rows)


