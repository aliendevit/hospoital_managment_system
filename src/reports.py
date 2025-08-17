import os
from datetime import datetime
from typing import List, Dict
from openpyxl import Workbook
from fpdf import FPDF

EXPORT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "exports")
os.makedirs(EXPORT_DIR, exist_ok=True)

# ---------------- Excel -----------------

def _excel_path(prefix: str) -> str:
    return os.path.join(EXPORT_DIR, f"{prefix}_{datetime.now():%Y%m%d}.xlsx")


def export_doctors_xlsx(doctors: List[Dict]) -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Doctors"
    ws.append(["ID","Name","Email","Age","Phone","Doctor #","Specialty","Max Patients"])
    for d in doctors:
        ws.append([
            d.get("id"), d.get("name"), d.get("email"), d.get("age"), d.get("phone"),
            d.get("doctor_number"), d.get("specialty"), d.get("max_patients")
        ])
    path = _excel_path("doctors")
    wb.save(path)
    return path


def export_patients_xlsx(patients: List[Dict]) -> str:
    wb = Workbook()
    ws = wb.active
    ws.title = "Patients"
    ws.append(["ID","Name","Email","Age","Phone","Patient #","Disease","Doctor ID"])
    for p in patients:
        ws.append([
            p.get("id"), p.get("name"), p.get("email"), p.get("age"), p.get("phone"),
            p.get("patient_number"), p.get("disease"), p.get("doctor_id")
        ])
    path = _excel_path("patients")
    wb.save(path)
    return path

# ---------------- PDF -----------------

class _TablePDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 14)
        self.cell(0, 10, self.title, ln=True, align='C')
        self.ln(2)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', '', 9)
        self.cell(0, 10, f"Page {self.page_no()}", align='C')


def _pdf_path(prefix: str) -> str:
    return os.path.join(EXPORT_DIR, f"{prefix}_{datetime.now():%Y%m%d}.pdf")


def export_doctors_pdf(doctors: List[Dict]) -> str:
    pdf = _TablePDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.title = "Doctors Report"
    pdf.add_page()
    pdf.set_font('Helvetica', '', 11)

    headers = ["ID","Name","Email","Age","Phone","#","Specialty","Max"]
    widths = [10, 35, 45, 10, 28, 18, 30, 14]

    # Header row
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1)
    pdf.ln(8)

    # Rows
    for d in doctors:
        row = [
            str(d.get("id", "")), d.get("name", ""), d.get("email", ""), str(d.get("age", "")),
            d.get("phone", ""), d.get("doctor_number", ""), d.get("specialty", ""),
            str(d.get("max_patients", ""))
        ]
        for val, w in zip(row, widths):
            pdf.cell(w, 8, val[:int(w*1.5)], border=1)
        pdf.ln(8)

    path = _pdf_path("doctors")
    pdf.output(path)
    return path


def export_patients_pdf(patients: List[Dict]) -> str:
    pdf = _TablePDF()
    pdf.set_auto_page_break(True, margin=15)
    pdf.title = "Patients Report"
    pdf.add_page()
    pdf.set_font('Helvetica', '', 11)

    headers = ["ID","Name","Email","Age","Phone","#","Disease","Doctor ID"]
    widths = [10, 35, 45, 10, 28, 20, 30, 20]

    # Header row
    for h, w in zip(headers, widths):
        pdf.cell(w, 8, h, border=1)
    pdf.ln(8)

    for p in patients:
        row = [
            str(p.get("id", "")), p.get("name", ""), p.get("email", ""), str(p.get("age", "")),
            p.get("phone", ""), p.get("patient_number", ""), p.get("disease", ""), str(p.get("doctor_id", ""))
        ]
        for val, w in zip(row, widths):
            pdf.cell(w, 8, val[:int(w*1.5)], border=1)
        pdf.ln(8)

    path = _pdf_path("patients")
    pdf.output(path)
    return path