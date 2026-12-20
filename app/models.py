from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    tax_id = Column(String(100), nullable=True)

    purchase_orders = relationship("PurchaseOrder", back_populates="supplier")


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(Integer, primary_key=True, index=True)
    po_number = Column(String(50), unique=True, nullable=False, index=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)
    total_amount = Column(Float, nullable=False)
    currency = Column(String(10), default="TND")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    supplier = relationship("Supplier", back_populates="purchase_orders")
    items = relationship("PurchaseOrderItem", back_populates="purchase_order", cascade="all, delete-orphan")


class PurchaseOrderItem(Base):
    __tablename__ = "purchase_order_items"

    id = Column(Integer, primary_key=True, index=True)
    purchase_order_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=False)
    sku = Column(String(50), nullable=False, index=True)
    description = Column(String(255), nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)

    purchase_order = relationship("PurchaseOrder", back_populates="items")


class InvoiceStaging(Base):
    __tablename__ = "invoices_staging"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String(100), nullable=True, index=True)
    po_number_extracted = Column(String(50), nullable=True, index=True)
    supplier_name_extracted = Column(String(200), nullable=True)
    matched_supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    matched_po_id = Column(Integer, ForeignKey("purchase_orders.id"), nullable=True)
    extracted_total = Column(Float, nullable=True)
    source_file = Column(String(255), nullable=False)
    status = Column(String(30), nullable=False, default="PENDING_REVIEW")  # MATCHED, PENDING_REVIEW, VALIDATED
    discrepancies = Column(JSON, default=list)  # Liste des écarts détectés
    raw_extracted_data = Column(JSON, default=dict)  # Données structurées brutes extraites du PDF
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))