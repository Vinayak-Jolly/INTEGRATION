"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2026-01-18

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create agent_states table
    op.create_table(
        'agent_states',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('agent_id', sa.String(length=255), nullable=False),
        sa.Column('goal', sa.Text(), nullable=True),
        sa.Column('state', sa.String(length=50), nullable=False),
        sa.Column('messages_sent', sa.Integer(), nullable=True),
        sa.Column('max_messages', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('updated_at', sa.DateTime(), nullable=True),
        sa.Column('metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_agent_states_agent_id'), 'agent_states', ['agent_id'], unique=True)
    op.create_index(op.f('ix_agent_states_id'), 'agent_states', ['id'], unique=False)

    # Create goals table
    op.create_table(
        'goals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('agent_id', sa.String(length=255), nullable=False),
        sa.Column('goal_text', sa.Text(), nullable=False),
        sa.Column('status', sa.String(length=50), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('outcome', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_goals_agent_id'), 'goals', ['agent_id'], unique=False)
    op.create_index(op.f('ix_goals_id'), 'goals', ['id'], unique=False)

    # Create outreach_messages table
    op.create_table(
        'outreach_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('agent_id', sa.String(length=255), nullable=False),
        sa.Column('goal_id', sa.Integer(), nullable=True),
        sa.Column('message_content', sa.Text(), nullable=False),
        sa.Column('message_type', sa.String(length=50), nullable=False),
        sa.Column('recipient', sa.String(length=255), nullable=True),
        sa.Column('sent_at', sa.DateTime(), nullable=True),
        sa.Column('response_received', sa.Text(), nullable=True),
        sa.Column('response_at', sa.DateTime(), nullable=True),
        sa.Column('metadata', postgresql.JSON(astext_type=sa.Text()), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_outreach_messages_agent_id'), 'outreach_messages', ['agent_id'], unique=False)
    op.create_index(op.f('ix_outreach_messages_id'), 'outreach_messages', ['id'], unique=False)

    # Create outcome_events table
    op.create_table(
        'outcome_events',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('agent_id', sa.String(length=255), nullable=False),
        sa.Column('goal_id', sa.Integer(), nullable=True),
        sa.Column('event_type', sa.String(length=100), nullable=False),
        sa.Column('event_data', postgresql.JSON(astext_type=sa.Text()), nullable=False),
        sa.Column('emitted_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_outcome_events_agent_id'), 'outcome_events', ['agent_id'], unique=False)
    op.create_index(op.f('ix_outcome_events_id'), 'outcome_events', ['id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_outcome_events_id'), table_name='outcome_events')
    op.drop_index(op.f('ix_outcome_events_agent_id'), table_name='outcome_events')
    op.drop_table('outcome_events')
    
    op.drop_index(op.f('ix_outreach_messages_id'), table_name='outreach_messages')
    op.drop_index(op.f('ix_outreach_messages_agent_id'), table_name='outreach_messages')
    op.drop_table('outreach_messages')
    
    op.drop_index(op.f('ix_goals_id'), table_name='goals')
    op.drop_index(op.f('ix_goals_agent_id'), table_name='goals')
    op.drop_table('goals')
    
    op.drop_index(op.f('ix_agent_states_id'), table_name='agent_states')
    op.drop_index(op.f('ix_agent_states_agent_id'), table_name='agent_states')
    op.drop_table('agent_states')
