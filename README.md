# Invoice Reconcile API

Mini-pipeline backend d'automatisation et de rapprochement de **factures fournisseurs (PDF)** avec un **référentiel interne de bons de commande** (SQL), inspiré des workflows d'intégration ERP / SI d'entreprise.

## Architecture du flux

```text
Facture PDF ──► POST /invoices/upload (FastAPI)
                        │
                        ▼
              Extraction & Parsing (pdfplumber + regex)
                        │
                        ▼
           Rapprochement (SQLAlchemy + rapidfuzz)
           • Fournisseur (exact / fuzzy ≥ 80%)
           • Bon de commande (PO)
           • Montant total & lignes (SKU, qté, PU)
                        │
                        ▼
         Base tampon (`invoices_staging` / PostgreSQL)
           • MATCHED        → prêt pour intégration
           • PENDING_REVIEW → anomalies détaillées + PDF source
           • VALIDATED      → validé manuellement via PATCH