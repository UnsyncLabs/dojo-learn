# SPDX-License-Identifier: MIT
# Copyright (C) 2026 Joshua Garcia Nieves (Y0shm4st3r)
# Escrito con Codex (gpt-6.2-sol)
"""Generate a tiny PDF with direct or named destinations and readable text."""

HEADINGS = ("Seed trays", "Watering schedule", "Soil preparation")
BOOKMARKS = ("Chapter 1: Seeds", "Chapter 2: Water", "Chapter 3: Soil")


def pdf_book(outline=None, paragraph_gap=48, drm=False):
    names = "/Names << /Dests << /Names [(water) [6 0 R /Fit]] >> >>" if outline == "named" else ""
    toc = "/Outlines 10 0 R" if outline else ""
    objects = [f"<< /Type /Catalog /Pages 2 0 R {toc} {names} >>",
               "<< /Type /Pages /Kids [4 0 R 6 0 R 8 0 R] /Count 3 >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    for i, heading in enumerate(HEADINGS):
        objects.append(f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
                       f"/Resources << /Font << /F1 3 0 R >> >> /Contents {5 + 2 * i} 0 R >>")
        content = (f"BT /F1 12 Tf 72 720 Td (Introduction to the chapter and the skills covered in each practice example.) Tj "
                   f"0 -{paragraph_gap} Td ({heading}) Tj 0 -14 Td (Read and practice the example.) Tj ET")
        objects.append(f"<< /Length {len(content)} >>\nstream\n{content}\nendstream")
    if outline:
        objects.extend([
            "<< /Type /Outlines /First 11 0 R /Last 13 0 R /Count 4 >>",
            f"<< /Title ({BOOKMARKS[0]}) /Parent 10 0 R /Dest [4 0 R /Fit] /Next 12 0 R "
            "/First 14 0 R /Last 14 0 R /Count 1 >>",
            f"<< /Title ({BOOKMARKS[1]}) /Parent 10 0 R /Dest "
            + ("(water)" if outline == "named" else "[6 0 R /Fit]") + " /Prev 11 0 R /Next 13 0 R >>",
            f"<< /Title ({BOOKMARKS[2]}) /Parent 10 0 R /Dest [8 0 R /Fit] /Prev 12 0 R >>",
            "<< /Title (Child section) /Parent 11 0 R /Dest [4 0 R /Fit] >>",
        ])
    encrypt = ""
    if drm:
        objects.append("<< /Filter /Adobe.PubSec /V 4 >>")
        encrypt = f"/Encrypt {len(objects)} 0 R"
    data = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{i} 0 obj\n{obj}\nendobj\n".encode("ascii"))
    xref = len(data)
    data.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for offset in offsets:
        data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    data.extend(f"trailer << /Size {len(objects) + 1} /Root 1 0 R {encrypt} >>\nstartxref\n{xref}\n%%EOF\n".encode("ascii"))
    return bytes(data)
