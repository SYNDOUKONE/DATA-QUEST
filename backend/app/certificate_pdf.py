from app.models import Certificate


def _pdf_string(value: str) -> bytes:
    encoded = value.encode("cp1252", errors="replace")
    encoded = bytes(byte if byte >= 32 else 32 for byte in encoded)
    return (
        encoded.replace(b"\\", b"\\\\")
        .replace(b"(", b"\\(")
        .replace(b")", b"\\)")
        .replace(b"\r", b"\\r")
        .replace(b"\n", b"\\n")
    )


def _text_line(text: str, x: int, y: int, size: int, font: bytes) -> bytes:
    return (
        b"BT /"
        + font
        + b" "
        + str(size).encode("ascii")
        + b" Tf 1 0 0 1 "
        + str(x).encode("ascii")
        + b" "
        + str(y).encode("ascii")
        + b" Tm ("
        + _pdf_string(text)
        + b") Tj ET\n"
    )


def generate_certificate_pdf(certificate: Certificate) -> bytes:
    stream = b"".join(
        [
            _text_line("DATA QUEST", 72, 760, 26, b"F1"),
            _text_line("Certificate of Completion", 72, 725, 16, b"F2"),
            _text_line(f"Learner: {certificate.user.username}", 72, 660, 20, b"F1"),
            _text_line(f"Course: {certificate.learning_path.title}", 72, 620, 14, b"F2"),
            _text_line(f"Issued on {certificate.issued_at.date().isoformat()}", 72, 580, 11, b"F2"),
            _text_line(f"Verification ID: {certificate.certificate_uid}", 72, 550, 11, b"F2"),
            _text_line(
                "Platform-issued certificate - not an accredited academic qualification.",
                72,
                80,
                10,
                b"F2",
            ),
        ]
    )
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"endstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    output = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(output))
        output.extend(f"{number} 0 obj\n".encode("ascii"))
        output.extend(obj)
        output.extend(b"\nendobj\n")
    xref_offset = len(output)
    output.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    output.extend(b"0000000000 65535 f \n")
    for offset in offsets:
        output.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    output.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    return bytes(output)
