from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_upload_invoice_ok():
    pdf_path = Path("sample_pdfs/facture_ok.pdf")
    with pdf_path.open("rb") as f:
        response = client.post(
            "/invoices/upload",
            files={"file": ("facture_ok.pdf", f, "application/pdf")},
        )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "MATCHED"
    assert data["discrepancies"] == []


def test_upload_invoice_ecart_and_validate():
    pdf_path = Path("sample_pdfs/facture_ecart.pdf")
    with pdf_path.open("rb") as f:
        response = client.post(
            "/invoices/upload",
            files={"file": ("facture_ecart.pdf", f, "application/pdf")},
        )
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "PENDING_REVIEW"
    assert len(data["discrepancies"]) > 0

    # Validation manuelle
    invoice_id = data["id"]
    val_response = client.patch(f"/invoices/{invoice_id}/validate")
    assert val_response.status_code == 200
    assert val_response.json()["status"] == "VALIDATED"