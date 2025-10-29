"""
Migration: Add user_addresses table
This migration adds the user_addresses table to support multiple MetaMask addresses per user.
"""

from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database configuration
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "hama123*")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "ivoto")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def run_migration():
    """Run the migration to add user_addresses table."""
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Create enum type for address types
        conn.execute(text("""
            CREATE TYPE addresstype AS ENUM (
                'primary',
                'admin', 
                'candidate',
                'voter'
            );
        """))
        
        # Create user_addresses table
        conn.execute(text("""
            CREATE TABLE user_addresses (
                id SERIAL PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                eth_address VARCHAR NOT NULL,
                address_type addresstype NOT NULL,
                is_active BOOLEAN DEFAULT TRUE,
                organization_id INTEGER REFERENCES organizations(id) ON DELETE SET NULL,
                election_id INTEGER REFERENCES elections(id) ON DELETE SET NULL,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
        """))
        
        # Create indexes
        conn.execute(text("CREATE INDEX idx_user_addresses_eth_address ON user_addresses(eth_address);"))
        conn.execute(text("CREATE INDEX idx_user_addresses_user_id ON user_addresses(user_id);"))
        conn.execute(text("CREATE INDEX idx_user_addresses_address_type ON user_addresses(address_type);"))
        conn.execute(text("CREATE INDEX idx_user_addresses_is_active ON user_addresses(is_active);"))
        
        # Create unique constraint for active addresses
        conn.execute(text("""
            CREATE UNIQUE INDEX idx_user_addresses_unique_active 
            ON user_addresses(eth_address) 
            WHERE is_active = TRUE;
        """))
        
        conn.commit()
        print("✅ Migration completed: user_addresses table created successfully")

if __name__ == "__main__":
    run_migration()
