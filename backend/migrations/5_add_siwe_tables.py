"""Add SIWE authentication tables

Revision ID: 5_add_siwe_tables
Revises: 4_add_authority_tokens
Create Date: 2024-01-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '5_add_siwe_tables'
down_revision = '4_add_authority_tokens'
branch_labels = None
depends_on = None


def upgrade():
    # Create nonces table
    op.create_table('nonces',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('nonce', sa.String(), nullable=False),
        sa.Column('used', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_nonces_id'), 'nonces', ['id'], unique=False)
    op.create_index(op.f('ix_nonces_nonce'), 'nonces', ['nonce'], unique=True)
    
    # Add eth_address column to voters table
    op.add_column('voters', sa.Column('eth_address', sa.String(), nullable=True))
    op.create_index(op.f('ix_voters_eth_address'), 'voters', ['eth_address'], unique=False)


def downgrade():
    # Remove eth_address column from voters table
    op.drop_index(op.f('ix_voters_eth_address'), table_name='voters')
    op.drop_column('voters', 'eth_address')
    
    # Drop nonces table
    op.drop_index(op.f('ix_nonces_nonce'), table_name='nonces')
    op.drop_index(op.f('ix_nonces_id'), table_name='nonces')
    op.drop_table('nonces')

