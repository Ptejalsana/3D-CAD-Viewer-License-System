# 3D Model Viewer — PostgreSQL Database Dumps (Schema + Data)

Generated on `2026-12-22` from PostgreSQL 18 (`pg_dump --inserts --column-inserts --no-owner --no-privileges`).

## Full Database Dumps (Separate Files per Database)
- **`LMS_with_data.sql`** (`12,475` bytes) — Complete SQL script (`CREATE DATABASE`, `LMS_schema`, tables, sequences, constraints, and `INSERT` data for `LMS`).
- **`LMS_with_data.dump`** (`12,922` bytes) — Binary custom-format `pg_dump -Fc` archive for `LMS` (recommended for cross-platform `pg_restore`).
- **`license_management_with_data.sql`** (`47,697` bytes) — Complete SQL script (schema + `INSERT` data for `license_management`).
- **`license_management_with_data.dump`** (`40,025` bytes) — Binary custom-format `pg_dump -Fc` archive for `license_management`.

## Per-Table Dumps (`tables/`)
- `tables/LMS_LMS_schema_companies.sql` (2 rows)
- `tables/LMS_LMS_schema_licenses.sql` (2 rows)
- `tables/LMS_LMS_schema_license_activations.sql` (2 rows)
- `tables/license_management_companies.sql` (1 row)
- `tables/license_management_licenses.sql` (11 rows)
- `tables/license_management_license_activations.sql` (15 rows)
- `tables/license_management_users.sql` (1 row)

## Restore Commands
```powershell
# Restore LMS (SQL plain format)
psql -h localhost -p 5432 -U postgres -d postgres -f database_dumps\LMS_with_data.sql

# Restore LMS (custom archive into an existing database)
pg_restore -h localhost -p 5432 -U postgres -d LMS --clean --if-exists --no-owner database_dumps\LMS_with_data.dump

# Restore license_management (SQL plain format)
psql -h localhost -p 5432 -U postgres -d postgres -f database_dumps\license_management_with_data.sql

# Restore license_management (custom archive into an existing database)
pg_restore -h localhost -p 5432 -U postgres -d license_management --clean --if-exists --no-owner database_dumps\license_management_with_data.dump
```
