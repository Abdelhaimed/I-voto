"""
Migration: Remove unique constraint on users.person_id
- Allows multiple users per person (differentiated by role and eth_address)
"""

from sqlalchemy import text
from database import engine

def upgrade():
    """Apply the migration."""
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        try:
            # Remove the unique constraint on person_id
            # PostgreSQL constraint name is typically: users_person_id_key
            conn.execute(text("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_person_id_key"))
            
            # Commit transaction
            trans.commit()
            print("Successfully removed unique constraint on users.person_id")
        except Exception as e:
            trans.rollback()
            print(f"Error removing constraint: {e}")
            raise

if __name__ == "__main__":
    upgrade()

