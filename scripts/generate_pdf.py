"""
Generate MedCore Health Clinical Guidelines PDF
"""
import os
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT

# Ensure output directory exists
output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "pdf")
os.makedirs(output_dir, exist_ok=True)
output_path = os.path.join(output_dir, "medcore_clinical_guidelines.pdf")

# Create PDF
doc = SimpleDocTemplate(output_path, pagesize=letter,
                        rightMargin=72, leftMargin=72,
                        topMargin=72, bottomMargin=18)

# Container for the 'Flowable' objects
elements = []

# Define styles
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='Center', alignment=TA_CENTER))
styles.add(ParagraphStyle(name='Title_Custom', fontSize=24, leading=28, alignment=TA_CENTER,
                          textColor=colors.HexColor('#1a5490'), spaceAfter=12))
styles.add(ParagraphStyle(name='Heading1_Custom', fontSize=16, leading=20, textColor=colors.HexColor('#1a5490'),
                          spaceAfter=12, spaceBefore=12, fontName='Helvetica-Bold'))
styles.add(ParagraphStyle(name='Heading2_Custom', fontSize=14, leading=18, textColor=colors.HexColor('#2a6aa0'),
                          spaceAfter=10, spaceBefore=10, fontName='Helvetica-Bold'))

# Title Page
title = Paragraph("<b>MedCore Health</b><br/>Clinical Guidelines Manual", styles['Title_Custom'])
elements.append(Spacer(1, 2*inch))
elements.append(title)
elements.append(Spacer(1, 0.2*inch))

subtitle = Paragraph("Evidence-Based Treatment Protocols & Standards of Care", styles['Center'])
elements.append(subtitle)
elements.append(Spacer(1, 0.3*inch))

version_info = Paragraph("Version 2.1 | Last Updated: January 2025", styles['Center'])
elements.append(version_info)
elements.append(Spacer(1, 0.5*inch))

disclaimer = Paragraph("<i>For use by MedCore Health medical staff only. These guidelines are based on "
                      "current evidence-based medicine and should be adapted to individual patient needs.</i>",
                      styles['Center'])
elements.append(disclaimer)
elements.append(PageBreak())

# ===== SECTION 1: Diabetes Type 2 Treatment Protocol =====
elements.append(Paragraph("1. Diabetes Type 2 Treatment Protocol", styles['Heading1_Custom']))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("1.1 Overview", styles['Heading2_Custom']))
elements.append(Paragraph(
    "Type 2 diabetes mellitus (T2DM) management at MedCore Health follows a stepwise approach prioritizing "
    "lifestyle modification and metformin as first-line therapy, with HbA1c targets individualized based on "
    "patient age, comorbidities, and risk of hypoglycemia.",
    styles['Normal']
))
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("1.2 Metformin Dosing Protocol", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Initial Dose:</b> 500mg once daily with evening meal<br/>"
    "<b>Titration:</b> Increase by 500mg weekly as tolerated<br/>"
    "<b>Target Dose:</b> 1000mg twice daily (with breakfast and dinner)<br/>"
    "<b>Maximum Dose:</b> 2550mg/day (850mg three times daily)<br/>"
    "<b>Contraindications:</b> eGFR &lt;30 mL/min/1.73m², severe liver disease, active alcohol abuse, "
    "recent contrast administration (hold 48 hours before and after)",
    styles['Normal']
))
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("1.3 Monitoring Schedule", styles['Heading2_Custom']))
monitoring_data = [
    ['Test', 'Baseline', 'Follow-up', 'Target'],
    ['HbA1c', 'Yes', 'Every 3 months until stable,\nthen every 6 months', '<7% (individualized)'],
    ['Fasting Glucose', 'Yes', 'Daily (patient)\nMonthly (clinic)', '80-130 mg/dL'],
    ['Lipid Panel', 'Yes', 'Annually', 'LDL <100 mg/dL'],
    ['Kidney Function\n(eGFR, creatinine)', 'Yes', 'Every 6-12 months', 'eGFR >60'],
    ['Urine Albumin/Cr', 'Yes', 'Annually', '<30 mg/g'],
    ['Foot Examination', 'Yes', 'Every visit', 'No neuropathy'],
]
monitoring_table = Table(monitoring_data, colWidths=[2*inch, 1*inch, 1.8*inch, 1.5*inch])
monitoring_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 10),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
]))
elements.append(monitoring_table)
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("1.4 Lifestyle Recommendations", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Dietary Counseling:</b><br/>"
    "• Refer to MedCore registered dietitian for medical nutrition therapy<br/>"
    "• Target 500-750 calorie/day deficit for overweight patients<br/>"
    "• Emphasize low glycemic index foods, portion control, and carbohydrate consistency<br/>"
    "• Mediterranean or DASH diet patterns recommended<br/><br/>"
    "<b>Physical Activity:</b><br/>"
    "• Minimum 150 minutes/week moderate-intensity aerobic activity<br/>"
    "• Resistance training 2-3 times per week<br/>"
    "• Reduce sedentary time; interrupt sitting every 30 minutes<br/><br/>"
    "<b>Self-Management Education:</b><br/>"
    "• Enroll in MedCore Diabetes Self-Management Education (DSME) program<br/>"
    "• Provide glucose meter and teach self-monitoring technique<br/>"
    "• Educate on recognition and treatment of hypoglycemia",
    styles['Normal']
))
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("1.5 Treatment Escalation Criteria", styles['Heading2_Custom']))
elements.append(Paragraph(
    "If HbA1c remains ≥7% after 3 months on maximum tolerated metformin dose:<br/>"
    "• Add GLP-1 receptor agonist (preferred if cardiovascular disease or obesity present)<br/>"
    "• Add SGLT2 inhibitor (preferred if heart failure or CKD present)<br/>"
    "• Add DPP-4 inhibitor or basal insulin if above agents contraindicated<br/>"
    "• Consult endocrinology if HbA1c >9% or difficult-to-control diabetes",
    styles['Normal']
))
elements.append(PageBreak())

# ===== SECTION 2: Hypertension Management =====
elements.append(Paragraph("2. Hypertension Management Guidelines", styles['Heading1_Custom']))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("2.1 Blood Pressure Targets", styles['Heading2_Custom']))
bp_targets_data = [
    ['Patient Population', 'BP Target'],
    ['Age <65 years', '<130/80 mmHg'],
    ['Age ≥65 years (if tolerated)', '<130/80 mmHg'],
    ['Diabetes mellitus', '<130/80 mmHg'],
    ['Chronic kidney disease', '<130/80 mmHg'],
    ['Coronary artery disease', '<130/80 mmHg'],
    ['Frail elderly or limited life expectancy', '<140/90 mmHg (individualized)'],
]
bp_table = Table(bp_targets_data, colWidths=[3.5*inch, 2.5*inch])
bp_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 10),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
]))
elements.append(bp_table)
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("2.2 First-Line Antihypertensive Medications", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>ACE Inhibitors (preferred in diabetes, CKD, heart failure):</b><br/>"
    "• Lisinopril: Start 10mg daily, titrate to 20-40mg daily<br/>"
    "• Monitor potassium and creatinine 1-2 weeks after initiation<br/>"
    "• Contraindicated in pregnancy, bilateral renal artery stenosis, history of angioedema<br/><br/>"
    "<b>Calcium Channel Blockers (preferred in elderly, Black patients):</b><br/>"
    "• Amlodipine: Start 5mg daily, titrate to 10mg daily<br/>"
    "• Well-tolerated; may cause peripheral edema<br/><br/>"
    "<b>Thiazide Diuretics:</b><br/>"
    "• Chlorthalidone: 12.5-25mg daily (preferred over hydrochlorothiazide)<br/>"
    "• Monitor electrolytes, particularly in elderly patients",
    styles['Normal']
))
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("2.3 Treatment Escalation Criteria", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Step 1:</b> Lifestyle modification + single first-line agent<br/>"
    "<b>Step 2:</b> If BP not at goal after 1 month at maximum dose, add second agent from different class<br/>"
    "<b>Step 3:</b> If BP not at goal, add third agent; consider secondary hypertension workup<br/>"
    "<b>Step 4:</b> Refer to cardiology or nephrology for resistant hypertension (BP uncontrolled on ≥3 agents including diuretic)<br/><br/>"
    "<b>Hypertensive Urgency (BP ≥180/120 without end-organ damage):</b><br/>"
    "• Reinitiate or intensify antihypertensive therapy<br/>"
    "• Follow-up within 24-48 hours<br/><br/>"
    "<b>Hypertensive Emergency (BP ≥180/120 WITH end-organ damage):</b><br/>"
    "• Immediate transfer to emergency department<br/>"
    "• Do not attempt to normalize BP in outpatient setting",
    styles['Normal']
))
elements.append(Spacer(1, 0.15*inch))

elements.append(Paragraph("2.4 Lifestyle Modifications", styles['Heading2_Custom']))
elements.append(Paragraph(
    "• <b>DASH diet:</b> Emphasize fruits, vegetables, whole grains, low-fat dairy<br/>"
    "• <b>Sodium restriction:</b> &lt;2,300 mg/day (ideal &lt;1,500 mg/day)<br/>"
    "• <b>Weight loss:</b> Target BMI 18.5-24.9 kg/m²<br/>"
    "• <b>Physical activity:</b> 90-150 min/week moderate-intensity aerobic exercise<br/>"
    "• <b>Alcohol moderation:</b> ≤2 drinks/day for men, ≤1 drink/day for women<br/>"
    "• <b>Smoking cessation:</b> Refer to MedCore Tobacco Cessation Program",
    styles['Normal']
))
elements.append(PageBreak())

# ===== SECTION 3: Medication Dosage Reference =====
elements.append(Paragraph("3. Medication Dosage Reference", styles['Heading1_Custom']))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("3.1 Metformin (Antihyperglycemic)", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Indications:</b> Type 2 diabetes mellitus, prediabetes prevention<br/>"
    "<b>Starting Dose:</b> 500mg PO once daily with dinner<br/>"
    "<b>Usual Dose:</b> 1000mg PO twice daily (with meals)<br/>"
    "<b>Maximum Dose:</b> 2550mg/day divided 2-3 times daily<br/>"
    "<b>Contraindications:</b> eGFR &lt;30 mL/min/1.73m², metabolic acidosis, severe liver disease<br/>"
    "<b>Warnings:</b> Risk of lactic acidosis (rare); hold before IV contrast or surgery<br/>"
    "<b>Side Effects:</b> GI upset (diarrhea, nausea), vitamin B12 deficiency with long-term use<br/>"
    "<b>Monitoring:</b> HbA1c every 3-6 months, annual kidney function, vitamin B12 every 1-2 years",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("3.2 Lisinopril (ACE Inhibitor)", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Indications:</b> Hypertension, heart failure, post-MI, diabetic nephropathy<br/>"
    "<b>Starting Dose:</b> 10mg PO once daily<br/>"
    "<b>Usual Dose:</b> 20-40mg PO once daily<br/>"
    "<b>Maximum Dose:</b> 80mg/day<br/>"
    "<b>Contraindications:</b> Pregnancy, history of angioedema, bilateral renal artery stenosis<br/>"
    "<b>Warnings:</b> Hyperkalemia, acute kidney injury (especially with volume depletion), first-dose hypotension<br/>"
    "<b>Side Effects:</b> Dry cough (5-10%), dizziness, hyperkalemia, elevated creatinine<br/>"
    "<b>Monitoring:</b> Blood pressure, potassium, and creatinine within 1-2 weeks after initiation or dose change",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("3.3 Amlodipine (Calcium Channel Blocker)", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Indications:</b> Hypertension, chronic stable angina, vasospastic angina<br/>"
    "<b>Starting Dose:</b> 5mg PO once daily<br/>"
    "<b>Usual Dose:</b> 5-10mg PO once daily<br/>"
    "<b>Maximum Dose:</b> 10mg/day<br/>"
    "<b>Contraindications:</b> Severe aortic stenosis, cardiogenic shock<br/>"
    "<b>Warnings:</b> May worsen heart failure; use with caution in severe hepatic impairment<br/>"
    "<b>Side Effects:</b> Peripheral edema (10-15%), headache, flushing, dizziness<br/>"
    "<b>Monitoring:</b> Blood pressure, heart rate, signs of edema or heart failure",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("3.4 Atorvastatin (HMG-CoA Reductase Inhibitor)", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Indications:</b> Hyperlipidemia, primary prevention of ASCVD (age 40-75 with diabetes or 10-year risk ≥7.5%), "
    "secondary prevention post-MI/stroke<br/>"
    "<b>Starting Dose:</b> 10-20mg PO once daily<br/>"
    "<b>Usual Dose:</b> 10-80mg PO once daily<br/>"
    "<b>Maximum Dose:</b> 80mg/day<br/>"
    "<b>Contraindications:</b> Active liver disease, pregnancy, breastfeeding<br/>"
    "<b>Warnings:</b> Myopathy/rhabdomyolysis (rare), new-onset diabetes, cognitive effects (controversial)<br/>"
    "<b>Side Effects:</b> Myalgias (5-10%), elevated liver enzymes, headache<br/>"
    "<b>Monitoring:</b> Lipid panel 4-12 weeks after initiation, then every 3-12 months; baseline ALT/AST (repeat if symptomatic); "
    "assess muscle symptoms at each visit",
    styles['Normal']
))
elements.append(PageBreak())

# ===== SECTION 4: Patient Discharge Procedures =====
elements.append(Paragraph("4. Patient Discharge Procedures", styles['Heading1_Custom']))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("4.1 Discharge Checklist", styles['Heading2_Custom']))
elements.append(Paragraph(
    "Complete ALL items before patient discharge:<br/><br/>"
    "☐ <b>Diagnosis:</b> Primary and secondary diagnoses clearly documented<br/>"
    "☐ <b>Treatment Summary:</b> Summary of hospital course and procedures performed<br/>"
    "☐ <b>Discharge Medications:</b> Complete medication list with indication for each medication<br/>"
    "☐ <b>Medication Reconciliation:</b> Compare discharge medications with home medications; document changes<br/>"
    "☐ <b>Patient Education:</b> Disease-specific education provided and documented<br/>"
    "☐ <b>Follow-up Appointments:</b> Scheduled before discharge (PCP within 7 days for high-risk patients)<br/>"
    "☐ <b>Red Flag Symptoms:</b> Patient educated on warning signs requiring immediate medical attention<br/>"
    "☐ <b>Discharge Summary:</b> Sent to PCP and relevant specialists within 24 hours<br/>"
    "☐ <b>DME/Home Services:</b> Orders placed for durable medical equipment or home health if needed<br/>"
    "☐ <b>Activity Restrictions:</b> Clearly communicated work/activity limitations<br/>"
    "☐ <b>Dietary Modifications:</b> Nutritional counseling provided if indicated",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("4.2 Medication Reconciliation Protocol", styles['Heading2_Custom']))
elements.append(Paragraph(
    "<b>Step 1:</b> Obtain complete list of home medications (including OTC, supplements, herbals)<br/>"
    "<b>Step 2:</b> Compare home medications with inpatient medications<br/>"
    "<b>Step 3:</b> Document medication changes:<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• <b>New medications:</b> Why started, duration of therapy<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• <b>Discontinued medications:</b> Why stopped<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• <b>Dose changes:</b> Why adjusted<br/>"
    "<b>Step 4:</b> Educate patient on each medication:<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• What it's for<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• How to take it<br/>"
    "&nbsp;&nbsp;&nbsp;&nbsp;• Common side effects<br/>"
    "<b>Step 5:</b> Provide written discharge medication list to patient and upload to MedCore Health Portal<br/>"
    "<b>Step 6:</b> Send medication list to outpatient pharmacy and PCP",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("4.3 Follow-Up Scheduling Guidelines", styles['Heading2_Custom']))
follow_up_data = [
    ['Risk Level', 'PCP Follow-Up', 'Specialist Follow-Up'],
    ['High Risk:\n• Recent MI/stroke\n• Uncontrolled diabetes (HbA1c >9%)\n• New diagnosis of heart failure\n• Multiple comorbidities',
     'Within 3-7 days', 'Within 1-2 weeks'],
    ['Moderate Risk:\n• New chronic disease diagnosis\n• Medication changes requiring monitoring',
     'Within 7-14 days', 'Within 2-4 weeks'],
    ['Low Risk:\n• Minor illness\n• Stable chronic conditions',
     'Within 2-4 weeks', 'As needed'],
]
follow_up_table = Table(follow_up_data, colWidths=[2.5*inch, 1.75*inch, 1.75*inch])
follow_up_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 10),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
]))
elements.append(follow_up_table)
elements.append(PageBreak())

# ===== SECTION 5: Emergency Escalation Protocol =====
elements.append(Paragraph("5. Emergency Escalation Protocol", styles['Heading1_Custom']))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("5.1 Escalation Criteria", styles['Heading2_Custom']))
elements.append(Paragraph(
    "Immediately escalate to senior physician or activate rapid response if patient exhibits:<br/><br/>"
    "<b>Cardiovascular:</b><br/>"
    "• Chest pain with ECG changes or troponin elevation<br/>"
    "• Systolic BP >180 mmHg or <90 mmHg with symptoms<br/>"
    "• Heart rate >130 bpm or <50 bpm with symptoms<br/>"
    "• New-onset arrhythmia or heart block<br/><br/>"
    "<b>Respiratory:</b><br/>"
    "• Respiratory rate >30 or <8 breaths/minute<br/>"
    "• Oxygen saturation <90% on room air<br/>"
    "• Severe dyspnea or work of breathing<br/><br/>"
    "<b>Neurological:</b><br/>"
    "• Acute altered mental status or confusion<br/>"
    "• New focal neurological deficits (stroke symptoms)<br/>"
    "• Seizure activity<br/>"
    "• Glasgow Coma Scale <12<br/><br/>"
    "<b>Metabolic:</b><br/>"
    "• Blood glucose >400 mg/dL or <60 mg/dL<br/>"
    "• Potassium >6.0 or <3.0 mEq/L<br/>"
    "• Acute kidney injury (creatinine increase >0.5 mg/dL)<br/><br/>"
    "<b>Other:</b><br/>"
    "• Signs of sepsis (fever + hypotension + altered mental status)<br/>"
    "• Acute severe pain unresponsive to initial management<br/>"
    "• Any patient condition causing nursing staff concern",
    styles['Normal']
))
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("5.2 Contact Chain (Available 24/7)", styles['Heading2_Custom']))
contact_data = [
    ['Role', 'Contact Method', 'Expected Response Time'],
    ['Supervising Physician', 'Page via MedCore operator', 'Within 5 minutes'],
    ['Rapid Response Team', 'Dial 777 from any hospital phone', 'Immediate (on-site within 3 min)'],
    ['Cardiology On-Call', 'Page via MedCore operator', 'Within 10 minutes'],
    ['Hospitalist On-Call', 'Page via MedCore operator', 'Within 10 minutes'],
    ['ICU Attending', 'Direct phone (in rapid response)', 'Within 5 minutes'],
    ['Emergency Department', 'Extension 1911', 'Immediate'],
]
contact_table = Table(contact_data, colWidths=[2*inch, 2.2*inch, 1.8*inch])
contact_table.setStyle(TableStyle([
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a5490')),
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('FONTSIZE', (0, 0), (-1, 0), 10),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
    ('GRID', (0, 0), (-1, -1), 1, colors.black),
]))
elements.append(contact_table)
elements.append(Spacer(1, 0.2*inch))

elements.append(Paragraph("5.3 Code Status Verification", styles['Heading2_Custom']))
elements.append(Paragraph(
    "Before any escalation or code activation:<br/>"
    "• <b>Verify code status</b> in patient chart (Full Code, DNR, DNI, etc.)<br/>"
    "• If code status unclear or not documented, assume <b>Full Code</b> and proceed with resuscitation<br/>"
    "• For DNR patients in distress, focus on comfort measures and symptom management<br/>"
    "• Contact family/healthcare proxy if time permits and patient unable to communicate preferences",
    styles['Normal']
))
elements.append(Spacer(1, 0.3*inch))

# Footer
elements.append(Spacer(1, 0.5*inch))
footer = Paragraph(
    "<i>MedCore Health Clinical Guidelines Manual v2.1 | For questions or suggested revisions, "
    "contact Medical Affairs at medaffairs@medcorehealth.org</i>",
    styles['Center']
)
elements.append(footer)

# Build PDF
doc.build(elements)

print(f"✓ PDF generated successfully: {output_path}")
print(f"  File size: {os.path.getsize(output_path) / 1024:.1f} KB")
