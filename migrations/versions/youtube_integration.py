"""Add YouTube models

Revision ID: youtube_integration
Revises: f6302ec575d4
Create Date: 2025-11-29 08:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from datetime import datetime, timezone


# revision identifiers, used by Alembic.
revision = 'youtube_integration'
down_revision = 'f6302ec575d4'
branch_labels = None
depends_on = None


def upgrade():
    # Create youtube_channels table
    op.create_table('youtube_channels',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('channel_id', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('thumbnail_url', sa.String(length=512), nullable=True),
        sa.Column('subscriber_count', sa.Integer(), nullable=True),
        sa.Column('video_count', sa.Integer(), nullable=True),
        sa.Column('view_count', sa.BigInteger(), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=True),
        sa.Column('language', sa.String(length=10), nullable=True),
        sa.Column('is_featured', sa.Boolean(), nullable=True),
        sa.Column('published_at', sa.String(length=50), nullable=True),
        sa.Column('cached_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('channel_id')
    )

    # Create youtube_videos table
    op.create_table('youtube_videos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('youtube_id', sa.String(length=50), nullable=False),
        sa.Column('title', sa.String(length=255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('thumbnail_url', sa.String(length=512), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('view_count', sa.BigInteger(), nullable=True),
        sa.Column('like_count', sa.Integer(), nullable=True),
        sa.Column('published_at', sa.String(length=50), nullable=True),
        sa.Column('channel_id', sa.Integer(), nullable=True),
        sa.Column('channel_title', sa.String(length=255), nullable=True),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('cached_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['channel_id'], ['youtube_channels.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('youtube_id')
    )

    # Create youtube_favorites table
    op.create_table('youtube_favorites',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('youtube_video_id', sa.Integer(), nullable=False),
        sa.Column('client_tag', sa.String(length=100), nullable=True),
        sa.Column('added_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['youtube_video_id'], ['youtube_videos.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    # Create youtube_history table
    op.create_table('youtube_history',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('youtube_video_id', sa.Integer(), nullable=False),
        sa.Column('client_id', sa.String(length=100), nullable=True),
        sa.Column('position_seconds', sa.Float(), nullable=True),
        sa.Column('watched_at', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['youtube_video_id'], ['youtube_videos.id'], ),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade():
    op.drop_table('youtube_history')
    op.drop_table('youtube_favorites')
    op.drop_table('youtube_videos')
    op.drop_table('youtube_channels')
