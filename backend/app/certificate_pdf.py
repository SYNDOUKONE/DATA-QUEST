from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from app.models import Certificate


def generate_certificate_pdf(certificate: Certificate) -> bytes:
    buffer = BytesIO()
    document = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    document.setTitle(f"DATA QUEST Certificate {certificate.certificate_uid}")
    document.setFont("Helvetica-Bold", 26)
    document.drawCentredString(width / 2, height - 120, "DATA QUEST")
    document.setFont("Helvetica", 16)
    document.drawCentredString(width / 2, height - 155, "Certificate of Completion")
    document.setFont("Helvetica-Bold", 20)
    document.drawCentredString(width / 2, height - 225, certificate.user.username)
    document.setFont("Helvetica", 14)
    document.drawCentredString(width / 2, height - 265, certificate.learning_path.title)
    document.setFont("Helvetica", 11)
    document.drawCentredString(width / 2, height - 315, f"Issued on {certificate.issued_at.date().isoformat()}")
    document.drawCentredString(width / 2, height - 345, f"Verification ID: {certificate.certificate_uid}")
    document.setFont("Helvetica-Oblique", 10)
    document.drawCentredString(width / 2, 80, "Platform-issued certificate — not an accredited academic qualification.")
    document.save()
    return buffer.getvalue()
