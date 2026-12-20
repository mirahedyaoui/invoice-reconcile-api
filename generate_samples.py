from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUTPUT_DIR = Path("sample_pdfs")
OUTPUT_DIR.mkdir(exist_ok=True)


def create_invoice_pdf(
    filename: str,
    invoice_number: str,
    supplier_name: str,
    po_number: str,
    items: list[tuple[str, str, int, float]],
    total: float,
):
    filepath = OUTPUT_DIR / filename
    c = canvas.Canvas(str(filepath), pagesize=A4)
    width, height = A4

    # En-tête
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 60, "FACTURE FOURNISSEUR")

    c.setFont("Helvetica", 11)
    c.drawString(50, height - 100, f"Fournisseur: {supplier_name}")
    c.drawString(50, height - 120, f"Numero Facture: {invoice_number}")
    c.drawString(50, height - 140, f"Bon de Commande: {po_number}")

    # Tableau des lignes
    y = height - 190
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "SKU")
    c.drawString(130, y, "Description")
    c.drawString(360, y, "Qte")
    c.drawString(420, y, "PU (TND)")
    c.drawString(500, y, "Sous-total")
    y -= 20

    c.setFont("Helvetica", 10)
    for sku, desc, qty, price in items:
        subtotal = qty * price
        c.drawString(50, y, sku)
        c.drawString(130, y, desc)
        c.drawString(360, y, str(qty))
        c.drawString(420, y, f"{price:.2f}")
        c.drawString(500, y, f"{subtotal:.2f}")
        y -= 20

    # Total
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(360, y, f"Total TTC: {total:.2f} TND")

    c.save()
    print(f"PDF généré : {filepath}")


if __name__ == "__main__":
    # 1. Facture parfaitement conforme à PO-2026-1001
    create_invoice_pdf(
        filename="facture_ok.pdf",
        invoice_number="INV-2026-001",
        supplier_name="Atlas Distribution SARL",
        po_number="PO-2026-1001",
        items=[
            ("ART-101", "Carton standard 40x30", 100, 5.50),
            ("ART-102", "Film etirable industriel", 20, 50.00),
        ],
        total=1550.00,
    )

    # 2. Facture avec faute sur le nom fournisseur + écart de quantité et de prix
    create_invoice_pdf(
        filename="facture_ecart.pdf",
        invoice_number="INV-2026-002",
        supplier_name="Mediterranee Emballage",
        po_number="PO-2026-1002",
        items=[
            ("EMB-201", "Palette bois EUR", 45, 35.00),
            ("EMB-202", "Sachets alimentaires 1kg", 50, 20.00),
        ],
        total=2575.00,
    )

    # 3. Facture avec PO et fournisseur inconnus
    create_invoice_pdf(
        filename="facture_inconnue.pdf",
        invoice_number="INV-2026-003",
        supplier_name="Nouveau Fournisseur XYZ",
        po_number="PO-9999-0000",
        items=[
            ("XYZ-001", "Materiel divers", 10, 100.00),
        ],
        total=1000.00,
    )