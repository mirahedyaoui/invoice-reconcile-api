import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from fastapi.responses import FileResponse 

from app.database import Base, engine, get_db
from app.models import InvoiceStaging
from app.schemas import InvoiceStagingResponse
from app.services.extractor import extract_invoice_data
from app.services.matcher import reconcile_invoice

# Crée les tables si elles n'existent pas encore
Base.metadata.create_all(bind=engine)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

app = FastAPI(
    title="Invoice Reconcile API",
    description="Mini-pipeline d'extraction de factures PDF et de rapprochement avec un référentiel de bons de commande.",
    version="1.0.0",
)

@app.get("/", include_in_schema=False)
def serve_frontend():
    return FileResponse("static/index.html")

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/invoices/upload", response_model=InvoiceStagingResponse, status_code=201)
def upload_invoice(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Seuls les fichiers PDF sont acceptés.")

    # Sauvegarde du document source avec un nom unique
    unique_name = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = UPLOAD_DIR / unique_name
    with file_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 1. Extraction du PDF
    try:
        extracted = extract_invoice_data(str(file_path))
    except Exception as exc:
        raise HTTPException(status_code=422, detail=f"Erreur lors de la lecture du PDF : {exc}")

    # 2. Rapprochement avec le référentiel SQL
    reconciliation = reconcile_invoice(db, extracted)

    # 3. Enregistrement dans la base tampon
    staging_record = InvoiceStaging(
        invoice_number=extracted.get("invoice_number"),
        po_number_extracted=extracted.get("po_number"),
        supplier_name_extracted=extracted.get("supplier_name"),
        matched_supplier_id=reconciliation["matched_supplier_id"],
        matched_po_id=reconciliation["matched_po_id"],
        extracted_total=extracted.get("total_amount"),
        source_file=str(file_path),
        status=reconciliation["status"],
        discrepancies=reconciliation["discrepancies"],
        raw_extracted_data=extracted,
    )
    db.add(staging_record)
    db.commit()
    db.refresh(staging_record)

    return staging_record


@app.get("/invoices", response_model=list[InvoiceStagingResponse])
def list_invoices(
    status: Optional[str] = Query(default=None, description="Filtrer par statut: MATCHED, PENDING_REVIEW, VALIDATED"),
    db: Session = Depends(get_db),
):
    query = db.query(InvoiceStaging)
    if status:
        query = query.filter(InvoiceStaging.status == status.upper())
    return query.order_by(InvoiceStaging.created_at.desc()).all()


@app.get("/invoices/{invoice_id}", response_model=InvoiceStagingResponse)
def get_invoice(invoice_id: int, db: Session = Depends(get_db)):
    record = db.query(InvoiceStaging).filter(InvoiceStaging.id == invoice_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Facture introuvable.")
    return record


@app.patch("/invoices/{invoice_id}/validate", response_model=InvoiceStagingResponse)
def validate_invoice(invoice_id: int, db: Session = Depends(get_db)):
    record = db.query(InvoiceStaging).filter(InvoiceStaging.id == invoice_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Facture introuvable.")

    if record.status == "VALIDATED":
        return record

    record.status = "VALIDATED"
    db.commit()
    db.refresh(record)
    return record