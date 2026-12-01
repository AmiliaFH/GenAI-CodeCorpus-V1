"""
SQLite migration tool with rollback.
Executes SQL migrations from a file, tracks in migrations table, and rolls back on error.
"""
import sqlite3
import sys
import os


def get_db_connection(db_path="migrations.db"):
    """Create and return a database connection."""
    conn = sqlite3.connect(db_path)
    conn.isolation_level = None  # Autocommit mode off - we'll handle transactions manually
    return conn


def create_migrations_table(conn):
    """Create migrations tracking table if it doesn't exist."""
    cursor = conn.cursor()
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS migrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                migration_file TEXT NOT NULL,
                executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
        print("✓ Migrations table ready")
    except sqlite3.Error as e:
        print(f"✗ Error creating migrations table: {e}")
        conn.rollback()
        raise


def read_migration_file(file_path):
    """Read and parse SQL statements from migration file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Migration file not found: {file_path}")
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Split statements by semicolon and filter empty ones
    statements = [stmt.strip() for stmt in content.split(';') if stmt.strip()]
    return statements


def execute_migrations(migration_file):
    """Execute SQL migrations from a file with rollback on error."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Create migrations tracking table
        create_migrations_table(conn)
        
        # Read migration statements
        statements = read_migration_file(migration_file)
        
        if not statements:
            print("⚠ No statements found in migration file")
            conn.close()
            return
        
        print(f"\nExecuting {len(statements)} statement(s) from {migration_file}...\n")
        
        # Execute each statement
        for idx, statement in enumerate(statements, 1):
            try:
                conn.execute("BEGIN TRANSACTION")
                cursor.execute(statement)
                conn.commit()
                print(f"  [{idx}/{len(statements)}] ✓ Success")
            except sqlite3.Error as e:
                conn.rollback()
                print(f"  [{idx}/{len(statements)}] ✗ Error: {e}")
                print(f"  Statement: {statement[:80]}...")
                print("\n✗ Migration failed - all changes rolled back")
                return False
        
        # Record migration completion
        try:
            conn.execute("BEGIN TRANSACTION")
            cursor.execute(
                "INSERT INTO migrations (migration_file) VALUES (?)",
                (os.path.basename(migration_file),)
            )
            conn.commit()
        except sqlite3.Error as e:
            conn.rollback()
            print(f"✗ Error recording migration: {e}")
            return False
        
        print(f"\n✓ Migration completed successfully")
        conn.close()
        return True
    
    except FileNotFoundError as e:
        print(f"✗ {e}")
        return False
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        return False


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python script.py <migration_file>")
        print("Example: python script.py migrations.sql")
        sys.exit(1)
    
    migration_file = sys.argv[1]
    success = execute_migrations(migration_file)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
