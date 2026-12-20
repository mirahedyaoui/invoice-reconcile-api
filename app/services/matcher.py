from sqlalchemy.orm import Session
from rapidfuzz import fuzz, process
from app.models import Supplier, PurchaseOrder


def reconcile_invoice(db: Session, extracted: dict) -> dict:
    """
    Rapproche les données extraites d'une facture avec le référentiel SQL.
    Retourne le statut ('MATCHED' ou 'PENDING_REVIEW'), les IDs trouvés et la liste des écarts.
    """
    discrepancies: list[str] = []
    matched_supplier = None
    matched_po = None

    # 1. Rapprochement du fournisseur (exact ou fuzzy matching)
    supplier_name = extracted.get("supplier_name")
    if not supplier_name:
        discrepancies.append("Nom du fournisseur manquant dans le PDF.")
    else:
        all_suppliers = db.query(Supplier).all()
        supplier_map = {s.name: s for s in all_suppliers}

        # Correspondance exacte (insensible à la casse)
        for s in all_suppliers:
            if s.name.lower() == supplier_name.lower():
                matched_supplier = s
                break

        # Si pas de correspondance exacte, on tente le fuzzy matching
        if not matched_supplier and supplier_map:
            best_match = process.extractOne(
                supplier_name,
                supplier_map.keys(),
                scorer=fuzz.token_set_ratio,
            )
            if best_match and best_match[1] >= 80:
                matched_supplier = supplier_map[best_match[0]]
                discrepancies.append(
                    f"Fournisseur rapproché approximativement ('{supplier_name}' -> '{matched_supplier.name}', score: {best_match[1]:.0f}%)."
                )
            else:
                discrepancies.append(f"Fournisseur inconnu : '{supplier_name}'.")

    # 2. Rapprochement du bon de commande (PO)
    po_number = extracted.get("po_number")
    if not po_number:
        discrepancies.append("Numéro de bon de commande manquant dans le PDF.")
    else:
        matched_po = db.query(PurchaseOrder).filter(PurchaseOrder.po_number == po_number).first()
        if not matched_po:
            discrepancies.append(f"Bon de commande introuvable dans le référentiel : '{po_number}'.")

    # 3. Vérification du montant total et des lignes si le PO existe
    if matched_po:
        if matched_supplier and matched_po.supplier_id != matched_supplier.id:
            discrepancies.append(
                f"Le fournisseur de la facture ne correspond pas à celui du bon de commande {matched_po.po_number}."
            )

        extracted_total = extracted.get("total_amount")
        if extracted_total is None:
            discrepancies.append("Montant total manquant dans la facture.")
        elif abs(extracted_total - matched_po.total_amount) > 0.01:
            discrepancies.append(
                f"Écart de montant total : facture = {extracted_total:.2f} TND, PO = {matched_po.total_amount:.2f} TND."
            )

        # Comparaison ligne par ligne via le SKU
        po_items_by_sku = {item.sku: item for item in matched_po.items}
        for inv_item in extracted.get("items", []):
            sku = inv_item["sku"]
            if sku not in po_items_by_sku:
                discrepancies.append(f"Article inattendu sur la facture : {sku}.")
                continue

            po_item = po_items_by_sku[sku]
            if inv_item["quantity"] != po_item.quantity:
                discrepancies.append(
                    f"Écart de quantité pour {sku} : facture = {inv_item['quantity']}, PO = {po_item.quantity}."
                )
            if abs(inv_item["unit_price"] - po_item.unit_price) > 0.01:
                discrepancies.append(
                    f"Écart de prix unitaire pour {sku} : facture = {inv_item['unit_price']:.2f}, PO = {po_item.unit_price:.2f}."
                )

    status = "MATCHED" if len(discrepancies) == 0 else "PENDING_REVIEW"

    return {
        "status": status,
        "matched_supplier_id": matched_supplier.id if matched_supplier else None,
        "matched_po_id": matched_po.id if matched_po else None,
        "discrepancies": discrepancies,
    }