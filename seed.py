from app.database import Base, engine, SessionLocal
from app.models import Supplier, PurchaseOrder, PurchaseOrderItem


def seed_database():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        if db.query(Supplier).first():
            print("La base contient déjà des données. Seed ignoré.")
            return

        # Fournisseur 1
        s1 = Supplier(code="FRN-001", name="Atlas Distribution SARL", tax_id="1234567A/M/000")
        # Fournisseur 2
        s2 = Supplier(code="FRN-002", name="Mediterranee Emballages SA", tax_id="9876543B/M/000")
        db.add_all([s1, s2])
        db.flush()

        # Bon de commande 1
        po1 = PurchaseOrder(
            po_number="PO-2026-1001",
            supplier_id=s1.id,
            total_amount=1550.00,
            currency="TND",
            items=[
                PurchaseOrderItem(sku="ART-101", description="Carton standard 40x30", quantity=100, unit_price=5.50),
                PurchaseOrderItem(sku="ART-102", description="Film étirable industriel", quantity=20, unit_price=50.00),
            ],
        )

        # Bon de commande 2
        po2 = PurchaseOrder(
            po_number="PO-2026-1002",
            supplier_id=s2.id,
            total_amount=2400.00,
            currency="TND",
            items=[
                PurchaseOrderItem(sku="EMB-201", description="Palette bois EUR", quantity=40, unit_price=35.00),
                PurchaseOrderItem(sku="EMB-202", description="Sachets alimentaires 1kg (lot)", quantity=50, unit_price=20.00),
            ],
        )

        db.add_all([po1, po2])
        db.commit()
        print("Seed terminé : 2 fournisseurs et 2 bons de commande créés.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()