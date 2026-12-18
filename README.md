# Myntra Reconciliation Pipeline

A modular, PostgreSQL-backed data engineering and reconciliation project for Myntra e-commerce operations. Built to start cleanly on **Windows + PostgreSQL** today, while remaining structured to adopt **Power BI**, **Apache Airflow / Docker (WSL2)**, and **Azure** without reorganizing the repository.

---

## Project Overview

This repository houses the SQL scripts, Python automation, validation checks, and documentation for the **v2 Myntra Payment Reconciliation** system:

- **Order Types:** Both **PPMP** and **FBM** orders (expanded from v1's PPMP-only scope).
- **Data Scope:** Historical source data loaded for **August, September, and October** (with October as the active reporting period).
- **Core Focus:** Forward and reverse payment reconciliation (settled and unsettled reports), return tracking (retaining the latest return record), NOD, warehouse reports, Close Log, Bank Entries, and UTR reconciliation.
- **Database Schema:** Uses the existing PostgreSQL `myntra` schema inside the `recon` database.

---

## Project Structure

```text
myntra-reconciliation/
├── config/
│   └── settings.example.yaml     # Non-secret pipeline config templates
├── data/                         # Local only (gitignored)
│   ├── raw/                      # Original Myntra reports, untouched
│   ├── processed/                # Cleaned CSVs ready for loading
│   └── reference/                # Mapping files and reference lists
├── sql/
│   ├── 00_audit/                 # Database audit & inspection queries
│   ├── 01_schema/                # Table, key, and constraint definitions
│   ├── 02_staging/               # Staging-table loading scripts
│   ├── 03_transformations/       # Cleaning and transformation queries
│   ├── 04_views/                 # v_orders, v_payments, v_master, etc.
│   ├── 05_reconciliation/        # Payment, return, and UTR reconciliation
│   └── 06_validation/            # Row counts, duplicate checks, reconciliation tests
├── python/                       # Ingestion, cleaning, and data-quality scripts
├── tests/                        # Automated SQL & Python validation tests
├── docs/                         # Architecture, data dictionary, decisions, handover notes
├── logs/                         # Batch-level import logs and errors (gitignored)
├── reports/                      # Exported Excel/CSV reconciliation outputs
├── .env.example                  # DB credentials & path template (no real passwords)
├── .gitattributes                # Enforces LF line endings for WSL/Docker compatibility
├── .gitignore                    # Ignores .env, data/, logs/, __pycache__/
└── README.md                     # Project overview and setup instructions
```

### Folder Breakdown

| Folder | Purpose |
| --- | --- |
| `config/` | Non-secret configuration templates for pipeline parameters. |
| `data/raw/` | Original, unmodified source reports from Myntra and Uniware. |
| `data/processed/` | Cleaned CSV files prepared for staging/loading. |
| `data/reference/` | SKU mappings, lookup tables, and static reference lists. |
| `sql/00_audit/` | Inspection queries for row counts, constraints, duplicates, and schemas. |
| `sql/01_schema/` | DDL scripts for tables, primary keys, and check constraints. |
| `sql/02_staging/` | Scripts to load raw/processed files into staging tables. |
| `sql/03_transformations/` | Data cleaning, deduplication, and business-rule SQL queries. |
| `sql/04_views/` | Analytical and reporting views (`v_orders`, `v_payments`, `v_master`, etc.). |
| `sql/05_reconciliation/` | Forward/reverse payment, return, claim, and UTR reconciliation logic. |
| `sql/06_validation/` | Automated sanity checks (row counts, duplicates, balance checks). |
| `python/` | Ingestion, file preparation, and data-quality automation scripts. |
| `tests/` | Automated unit/integration tests for SQL and Python workflows. |
| `docs/` | Project guide, data dictionary, architectural decisions, and handover notes. |
| `logs/` | Batch-level import logs and error outputs (excluded from Git). |
| `reports/` | Generated Excel/CSV reconciliation summaries. |

### Future Drop-In Folders (Add Only When Needed)

You do **not** need to reorganize this project when adding new tools—simply add these folders at the root:

- `powerbi/` — `.pbix` / `.pbip` dashboard files, theme JSON files, and DAX measure documentation.
- `dags/` — Apache Airflow DAGs that orchestrate your existing `python/` and `sql/` scripts in sequence.
- `infra/` — Infrastructure-as-Code (Terraform / Bicep) templates for Azure or other cloud deployments.
- `.github/workflows/` — CI/CD workflows to run `tests/` and deploy updates automatically on push.

---

## Essential Day-One Config Files

### `.gitattributes`
Enforces Linux-compatible (`LF`) line endings on scripts so files work cleanly when later cloned into WSL2 or Docker containers:

```text
* text=auto
*.sh text eol=lf
*.py text eol=lf
*.sql text eol=lf
```

### `.gitignore`
Prevents secrets, raw company data, logs, and local virtual environments from being committed to Git:

```text
.env
data/
logs/
reports/*.xlsx
reports/*.csv
__pycache__/
*.pyc
.venv/
```

---

## Best Practices for Future Portability

1. **Use relative paths and `pathlib` in Python:** Write `Path("data") / "raw" / "orders.csv"` instead of hardcoded Windows paths like `D:\Projects\...`. This works identically on Windows, WSL2 Linux, and cloud containers.
2. **Store credentials in `.env`:** Keep database host, port, user, password, and schema names in environment variables rather than inside `.py` or `.sql` files. Commit only `.env.example`.
3. **Connect BI tools to views, not raw tables:** Point Power BI at `sql/04_views/` (e.g., `v_orders`, `v_payments`, `v_master`) so upstream SQL fixes automatically propagate to your dashboards.
4. **Keep SQL definitions in version control:** Always save table DDLs in `sql/01_schema/` and views in `sql/04_views/` so the entire database structure can be recreated on any machine or cloud database from scratch.

---

## Architecture & Migration FAQ (Future Reference)

### 1. Will this structure work with Power BI, Airflow, and Azure?
**Yes.** Separating raw/processed data, SQL transformations, Python scripts, docs, and tests is the standard pattern used in production data engineering repositories.
- **Power BI (Visualization):** Add a `powerbi/` folder for `.pbix`/`.pbip` files and DAX docs. Connect directly to `sql/04_views/` instead of raw staging tables or Excel files.
- **Apache Airflow (Orchestration):** Add a `dags/` folder. Your DAGs simply call your existing `python/` scripts and execute `sql/02_staging/` → `sql/03_transformations/` → `sql/05_reconciliation/` → `sql/06_validation/` in order.
- **Azure (Cloud):** Your local `data/` folder maps directly to Azure Data Lake Storage Gen2 / Blob Storage (`raw/` → Bronze, `processed/` → Silver, `reports/` → Gold). Add `infra/` for IaC templates and `.github/workflows/` for CI/CD.

### 2. Do I have to migrate everything to WSL when using Docker & Airflow?
**No need to migrate right now.**
- **Why WSL is recommended for Airflow/Docker:** Apache Airflow does not run natively on Windows, and Docker Desktop runs faster with fewer file-permission and volume-mount issues when files live inside the WSL2 Linux filesystem (`~/projects/...`) rather than mounted from a Windows drive (`D:\Projects\...`).
- **What to do now (PostgreSQL + Excel + Power BI):** Stay on Windows. Power BI Desktop is Windows-only, and local PostgreSQL/pgAdmin works smoothly there.
- **What to do later (Docker & Airflow):** Push this repository to GitHub from Windows, then run `git clone` inside WSL2. Because you use Git, relative paths, and LF line endings (`.gitattributes`), your code and folder layout work as-is with no manual migration.

### 3. When moving to WSL, do I have to migrate my database, tables, and views?
**No manual rebuilding is required.** You have two straightforward options:

- **Option A — Keep PostgreSQL on Windows (Zero migration):**
  Keep using pgAdmin and Power BI on Windows. Your Python scripts and Airflow DAGs in WSL2/Docker connect to your Windows PostgreSQL instance over the local network by updating `DB_HOST` in `.env` (inside Docker, typically `host.docker.internal`).

- **Option B — Move PostgreSQL into WSL2 or Docker later (5-minute transfer):**
  Use PostgreSQL's built-in `pg_dump` and `pg_restore` commands to export and restore the entire `myntra` schema—tables, data, constraints, and views together:

  ```bash
  # Export from Windows PostgreSQL
  pg_dump -U postgres -d recon -n myntra -F c -f myntra_backup.dump

  # Restore into WSL/Docker PostgreSQL
  pg_restore -U postgres -d recon -n myntra --clean --if-exists myntra_backup.dump
  ```
