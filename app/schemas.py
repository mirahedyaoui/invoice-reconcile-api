from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class InvoiceStagingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    invoice_number: str | None = None
    po_number_extracted: str | None = None
    supplier_name_extracted: str | None = None
    matched_supplier_id: int | None = None
    matched_po_id: int | None = None
    extracted_total: float | None = None
    source_file: str
    status: str
    discrepancies: list[str]
    raw_extracted_data: dict[str, Any]
    created_at: datetime
    updated_at: datetime