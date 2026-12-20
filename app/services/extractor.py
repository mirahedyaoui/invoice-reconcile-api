import re
import pdfplumber


def extract_invoice_data(pdf_path: str) -> dict:
    """
    Extrait le texte d'une facture PDF et parse les champs principaux en JSON.
    """
    full_text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text + "\n"

    # Extraction des champs d'en-tête
    supplier_match = re.search(r"Fournisseur\s*:\s*(.+)", full_text, re.IGNORECASE)
    invoice_match = re.search(r"Numero\s*Facture\s*:\s*(\S+)", full_text, re.IGNORECASE)
    po_match = re.search(r"Bon\s*de\s*Commande\s*:\s*(\S+)", full_text, re.IGNORECASE)
    total_match = re.search(r"Total\s*TTC\s*:\s*([\d.,]+)", full_text, re.IGNORECASE)

    total_amount = None
    if total_match:
        total_amount = float(total_match.group(1).replace(",", "."))

    # Extraction des lignes articles (format: SKU Description Qte PU Sous-total)
    items = []
    item_pattern = re.compile(
        r"^([A-Z]{2,5}-\d{3,5})\s+(.+?)\s+(\d+)\s+([\d.,]+)\s+([\d.,]+)$",
        re.MULTILINE,
    )
    for match in item_pattern.finditer(full_text):
        items.append(
            {
                "sku": match.group(1).strip(),
                "description": match.group(2).strip(),
                "quantity": int(match.group(3)),
                "unit_price": float(match.group(4).replace(",", ".")),
                "subtotal": float(match.group(5).replace(",", ".")),
            }
        )

    return {
        "invoice_number": invoice_match.group(1).strip() if invoice_match else None,
        "po_number": po_match.group(1).strip() if po_match else None,
        "supplier_name": supplier_match.group(1).strip() if supplier_match else None,
        "total_amount": total_amount,
        "items": items,
        "raw_text": full_text.strip(),
    }