from sqlalchemy import text

from config_loader import load_config
from db_connection import create_db_engine

def audit_database():
    config = load_config()
    schema = config["database"]["schema"]
    
    engine = create_db_engine()
    
    try:
        with engine.connect() as connection:
            with connection.begin():
                
                # Ensure this audit cannot modify database data
                connection.execute(text("SET TRANSACTION READ ONLY"))
                
                print("\n========== DATABASE AUDIT ==========")
                
                # 1. Database information
                db_info = connection.execute(text("""
                    SELECT 
                        current_database() AS database_name,
                        current_user AS database_user,
                        version() AS postgres_version; 
                """)).one()
                
                print("\nDATABASE INFORMATION")
                print(f"Database: {db_info.database_name}")
                print(f"User: {db_info.database_user}")
                print(f"PostgreSQL: {db_info.postgres_version.split(',')[0]}")
                
                # 2. User Schemas
                schemas = connection.execute(text("""
                        SELECT schema_name
                        FROM information_schema.schemata
                        WHERE schema_name NOT IN (
                            'information_schema',
                            'pg_catalog'
                        )
                        ORDER BY schema_name;
                """)).all()
                
                print("\nSCHEMAS")
                
                for row in schemas:
                    print(f"- {row.schema_name}")
                    
                # 3. Tables and views in the target schema
                objects = connection.execute(text("""
                        SELECT
                            table_name,
                            table_type 
                        FROM information_schema.tables
                        WHERE table_schema = :schema
                        ORDER BY table_type, table_name; 
                """), {"schema": schema}).fetchall()
                
                print(f"\nOBJECTS IN SCHEMA : {schema}")
                
                for obj in objects:
                    print(f"- {obj.table_name} ({obj.table_type})")
                
                # 4. Columns and data types
                columns = connection.execute(text("""
                        SELECT
                            table_name,
                            column_name,
                            data_type,
                            is_nullable
                        FROM information_schema.columns
                        WHERE table_schema = :schema
                        ORDER BY table_name, ordinal_position
                """), {"schema": schema}).fetchall()
                
                print(f"\nCOLUMN DETAILS")
                
                current_table = None
                
                for col in columns:
                    if current_table != col.table_name:
                        current_table = col.table_name
                        print(f"\n{current_table}")
                        
                    nullable = "NULL" if col.is_nullable == "YES" else "NOT NULL"

                    print(
                        f"  {col.column_name}: "
                        f"{col.data_type} ({nullable})"
                    )
                
                 # 5. Constraints
                constraints = connection.execute(text("""
                    SELECT
                        tc.table_name,
                        tc.constraint_name,
                        tc.constraint_type,
                        kcu.column_name
                    FROM information_schema.table_constraints tc
                    LEFT JOIN information_schema.key_column_usage kcu
                        ON tc.constraint_name = kcu.constraint_name
                        AND tc.table_schema = kcu.table_schema
                        AND tc.table_name = kcu.table_name
                    WHERE tc.table_schema = :schema
                    ORDER BY
                        tc.table_name,
                        tc.constraint_type,
                        tc.constraint_name;
                """), {"schema": schema}).fetchall()

                print("\nCONSTRAINTS")

                for constraint in constraints:
                    print(
                        f"- {constraint.table_name}: "
                        f"{constraint.constraint_name} "
                        f"[{constraint.constraint_type}] "
                        f"Column: {constraint.column_name}"
                    )

                # 6. Approximate row counts for ordinary tables
                row_counts = connection.execute(text("""
                    SELECT
                        c.relname AS table_name,
                        GREATEST(c.reltuples, 0)::BIGINT AS estimated_rows
                    FROM pg_class c
                    JOIN pg_namespace n
                        ON n.oid = c.relnamespace
                    WHERE n.nspname = :schema
                      AND c.relkind IN ('r', 'p')
                    ORDER BY c.relname;
                """), {"schema": schema}).fetchall()

                print("\nAPPROXIMATE ROW COUNTS")

                for row in row_counts:
                    print(f"- {row.table_name}: ~{row.estimated_rows}")

                # 7. Views
                views = connection.execute(text("""
                    SELECT
                        viewname,
                        definition
                    FROM pg_views
                    WHERE schemaname = :schema
                    ORDER BY viewname;
                """), {"schema": schema}).fetchall()

                print("\nVIEWS")

                for view in views:
                    print(f"- {view.viewname}")

                print("\n========== AUDIT COMPLETED ==========")
    finally:
        engine.dispose()

if __name__ == "__main__":
    audit_database()