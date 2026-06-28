import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def generate_aspice_pdf_report(parsed_space, traceability_findings, quality_evaluations):
    """Generates a professional PDF compliance report using ReportLab.
    
    Returns a bytes object containing the PDF content.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    primary_color = colors.HexColor("#1A365D")   # Deep navy blue
    secondary_color = colors.HexColor("#2B6CB0") # Slate blue
    warning_color = colors.HexColor("#DD6B20")   # Muted orange
    text_color = colors.HexColor("#2D3748")      # Dark gray
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=24,
        leading=28,
        textColor=primary_color,
        spaceAfter=10
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontSize=12,
        leading=16,
        textColor=secondary_color,
        spaceAfter=25
    )
    
    heading2_style = ParagraphStyle(
        'Heading2',
        parent=styles['Heading2'],
        fontSize=16,
        leading=20,
        textColor=primary_color,
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    normal_style = ParagraphStyle(
        'BodyText',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=text_color,
        spaceAfter=10
    )
    
    th_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontSize=9,
        leading=11,
        textColor=colors.whitesmoke,
        fontName='Helvetica-Bold'
    )
    
    td_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontSize=8.5,
        leading=11,
        textColor=text_color
    )
    
    story = []
    
    # --- Header / Cover Info ---
    story.append(Paragraph("AutoSPICE-Guard Audit Report", title_style))
    story.append(Paragraph("ASPICE Compliance & Bi-Directional Traceability Audit — ADAS Lane Keep Assist (LKA) System", subtitle_style))
    story.append(Spacer(1, 10))
    
    # --- Executive Summary Scorecard ---
    story.append(Paragraph("1. Executive Summary", heading2_style))
    
    num_sys_req = len(parsed_space["system_requirements"])
    num_sw_req = len(parsed_space["software_requirements"])
    num_arch = len(parsed_space["architecture_components"])
    num_tc = len(parsed_space["test_cases"])
    num_gaps = len(traceability_findings)
    
    num_non_compliant = sum(1 for e in quality_evaluations.values() if e.get("status") == "Non-Compliant")
    
    # Calculate score
    total_metrics = num_sw_req * 2 + num_arch  # Traceability + verification + arch
    successful_metrics = total_metrics - num_gaps - num_non_compliant
    compliance_score = max(0, int((successful_metrics / total_metrics) * 100)) if total_metrics > 0 else 100
    
    summary_text = f"""
    This audit report was compiled by the **AutoSPICE-Guard AI Agent**. It evaluates the Confluence workspace for 
    compliance with Automotive SPICE v3.1 processes: **SWE.1 (Software Requirements Analysis)**, 
    **SWE.2 (Software Architectural Design)**, and **SWE.6 (Software Verification)**.
    <br/><br/>
    <b>Overall ASPICE Documentation Compliance: {compliance_score}%</b>
    """
    story.append(Paragraph(summary_text, normal_style))
    
    # Summary Table
    summary_data = [
        [Paragraph("Metric", th_style), Paragraph("Count", th_style), Paragraph("Status / Findings", th_style)],
        [Paragraph("System Requirements (SYS.2)", td_style), Paragraph(str(num_sys_req), td_style), Paragraph("Baseline defined in SYS-01", td_style)],
        [Paragraph("Software Requirements (SWE.1)", td_style), Paragraph(str(num_sw_req), td_style), Paragraph(f"{num_non_compliant} Quality Violations detected", td_style)],
        [Paragraph("Software Architectural Components (SWE.2)", td_style), Paragraph(str(num_arch), td_style), Paragraph("Design architecture defined in SWE-02", td_style)],
        [Paragraph("Software Test Cases (SWE.6)", td_style), Paragraph(str(num_tc), td_style), Paragraph("Test Specification defined in SWE-06", td_style)],
        [Paragraph("Traceability / Verification Gaps", td_style), Paragraph(str(num_gaps), td_style), Paragraph("Missing links between processes", td_style)]
    ]
    
    t_summary = Table(summary_data, colWidths=[200, 70, 250])
    t_summary.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
        ('TOPPADDING', (0, 0), (-1, 0), 6),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
        ('TOPPADDING', (0, 1), (-1, -1), 6),
    ]))
    story.append(t_summary)
    story.append(Spacer(1, 20))
    
    # --- Traceability Findings ---
    story.append(Paragraph("2. Bi-Directional Traceability & Verification Gaps (SWE.1.BP5 / SWE.6.BP4)", heading2_style))
    story.append(Paragraph("ASPICE requires established bi-directional traceability between System Requirements and Software Requirements, and between Software Requirements and Test Cases. Gaps found are listed below:", normal_style))
    
    if traceability_findings:
        trace_data = [
            [Paragraph("Req ID", th_style), Paragraph("Type", th_style), Paragraph("Process Area", th_style), Paragraph("Description & Recommended Action", th_style)]
        ]
        for f in traceability_findings:
            trace_data.append([
                Paragraph(f["id"], td_style),
                Paragraph(f["type"], td_style),
                Paragraph(f["component"], td_style),
                Paragraph(f"{f['description']}<br/><b>Recommendation:</b> {f['fix_recommendation']}", td_style)
            ])
            
        t_trace = Table(trace_data, colWidths=[65, 85, 110, 260])
        t_trace.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ]))
        story.append(t_trace)
    else:
        story.append(Paragraph("No traceability gaps found. 100% of analyzed items have intact trace links.", normal_style))
    story.append(Spacer(1, 20))
    
    # --- Requirements Quality (SWE.1) ---
    story.append(Paragraph("3. Software Requirements Quality Analysis (SWE.1.BP4)", heading2_style))
    story.append(Paragraph("AI-generated review of software requirements against ISO 26262 / ASPICE parameters (Clarity, Testability, Completeness, Ambiguity):", normal_style))
    
    quality_data = [
        [Paragraph("Req ID", th_style), Paragraph("Status", th_style), Paragraph("Defect Type", th_style), Paragraph("Analysis & Suggested Rewrite", th_style)]
    ]
    
    for r_id, eval_res in quality_evaluations.items():
        status = eval_res.get("status", "Compliant")
        status_color = colors.HexColor("#38A169") if status == "Compliant" else colors.HexColor("#E53E3E")
        status_text = f"<font color='{status_color}'><b>{status}</b></font>"
        
        defect = eval_res.get("defect_type", "None")
        explanation = eval_res.get("explanation", "")
        rewrite = eval_res.get("suggested_rewrite", "")
        
        detail_para = f"{explanation}"
        if rewrite:
            detail_para += f"<br/><b>Suggested Rewrite:</b> <i>{rewrite}</i>"
            
        quality_data.append([
            Paragraph(r_id, td_style),
            Paragraph(status_text, td_style),
            Paragraph(defect, td_style),
            Paragraph(detail_para, td_style)
        ])
        
    t_quality = Table(quality_data, colWidths=[65, 65, 95, 295])
    t_quality.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
    ]))
    story.append(t_quality)
    story.append(Spacer(1, 20))
    
    # --- Sign-off Block ---
    story.append(Paragraph("4. Audit Authorization & Verification", heading2_style))
    sig_data = [
        [Paragraph("<b>Audit Performed By:</b> AutoSPICE-Guard AI Agent", td_style), Paragraph("<b>Signature:</b> <i>Authenticated System Log</i>", td_style)],
        [Paragraph("<b>Date of Audit:</b> 2026-06-28", td_style), Paragraph("<b>Release Status:</b> DRAFT / AUDIT SUMMARY", td_style)]
    ]
    t_sig = Table(sig_data, colWidths=[260, 260])
    t_sig.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t_sig)
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
