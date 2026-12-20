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


## Interface Web de validation

Une interface web légère (`static/index.html`) est servie directement par FastAPI sur **`http://127.0.0.1:8000/`**.

Elle permet de :
* **Uploader** une facture PDF en un clic et lancer son rapprochement automatique.
* **Filtrer** les factures par statut (`Toutes`, `À vérifier`, `Matchées`, `Validées`).
* **Visualiser** les écarts détectés et **valider manuellement** une facture en attente (`PENDING_REVIEW` → `VALIDATED`).

<!-- Remplace par le chemin de ta capture d'écran si tu en ajoutes une -->
![Interface Invoice Reconcile](docs/screenshot.png)