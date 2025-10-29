"""
Migration: Refactor candidate relationships
- Remove election_id from candidates table
- Remove candidate_list_id from candidates table  
- Create many-to-many relationship between candidate_lists and candidates
- Create association table candidate_list_candidates
"""

from sqlalchemy import text
from database import engine

def upgrade():
    """Apply the migration."""
    with engine.connect() as conn:
        # Start transaction
        trans = conn.begin()
        try:
            # Create the association table
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS candidate_list_candidates (
                    candidate_list_id INTEGER NOT NULL,
                    candidate_id INTEGER NOT NULL,
                    PRIMARY KEY (candidate_list_id, candidate_id),
                    FOREIGN KEY (candidate_list_id) REFERENCES candidate_lists (id),
                    FOREIGN KEY (candidate_id) REFERENCES candidates (id)
                )
            """))
            
            # Migrate existing data from candidate_list_id to the association table
            conn.execute(text("""
                INSERT INTO candidate_list_candidates (candidate_list_id, candidate_id)
                SELECT candidate_list_id, id 
                FROM candidates 
                WHERE candidate_list_id IS NOT NULL
            """))
            
            # Drop the old foreign key constraint and column
            conn.execute(text("ALTER TABLE candidates DROP CONSTRAINT IF EXISTS candidates_candidate_list_id_fkey"))
            conn.execute(text("ALTER TABLE candidates DROP COLUMN IF EXISTS candidate_list_id"))
            conn.execute(text("ALTER TABLE candidates DROP CONSTRAINT IF EXISTS candidates_election_id_fkey"))
            conn.execute(text("ALTER TABLE candidates DROP COLUMN IF EXISTS election_id"))
            
            # Drop the old unique constraint
            conn.execute(text("ALTER TABLE candidates DROP CONSTRAINT IF EXISTS uix_person_election"))
            
            # Commit transaction
            trans.commit()
            print("Migration 7 completed successfully: Refactored candidate relationships")
            
        except Exception as e:
            trans.rollback()
            print(f"Migration 7 failed: {e}")
            raise

def downgrade():
    """Rollback the migration."""
    with engine.connect() as conn:
        trans = conn.begin()
        try:
            # Add back the columns
            conn.execute(text("ALTER TABLE candidates ADD COLUMN election_id INTEGER"))
            conn.execute(text("ALTER TABLE candidates ADD COLUMN candidate_list_id INTEGER"))
            
            # Add back foreign key constraints
            conn.execute(text("""
                ALTER TABLE candidates 
                ADD CONSTRAINT candidates_election_id_fkey 
                FOREIGN KEY (election_id) REFERENCES elections (id)
            """))
            conn.execute(text("""
                ALTER TABLE candidates 
                ADD CONSTRAINT candidates_candidate_list_id_fkey 
                FOREIGN KEY (candidate_list_id) REFERENCES candidate_lists (id)
            """))
            
            # Migrate data back from association table
            conn.execute(text("""
                UPDATE candidates 
                SET candidate_list_id = clc.candidate_list_id
                FROM candidate_list_candidates clc
                WHERE candidates.id = clc.candidate_id
            """))
            
            # Drop the association table
            conn.execute(text("DROP TABLE IF EXISTS candidate_list_candidates"))
            
            trans.commit()
            print("Migration 7 rollback completed successfully")
            
        except Exception as e:
            trans.rollback()
            print(f"Migration 7 rollback failed: {e}")
            raise

if __name__ == "__main__":
    upgrade()
