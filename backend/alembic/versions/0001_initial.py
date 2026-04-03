"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-04-03
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "wallets",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("chain", sa.String(), nullable=False),
        sa.Column("address", sa.String(), nullable=False),
        sa.Column("label", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.UniqueConstraint("chain", "address", name="uq_wallet_chain_address"),
    )
    op.create_index("ix_wallets_chain", "wallets", ["chain"], unique=False)
    op.create_index("ix_wallets_address", "wallets", ["address"], unique=False)

    op.create_table(
        "wallet_activity",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("wallet_id", sa.Integer(), nullable=False),
        sa.Column("chain", sa.String(), nullable=False),
        sa.Column("tx_hash", sa.String(), nullable=False),
        sa.Column("event_type", sa.String(), nullable=False),
        sa.Column("direction", sa.String(), nullable=False),
        sa.Column("asset", sa.String(), nullable=True),
        sa.Column("amount", sa.Float(), nullable=True),
        sa.Column("counterparty", sa.String(), nullable=True),
        sa.Column("block_number", sa.Integer(), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("raw", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["wallet_id"], ["wallets.id"], ),
    )
    op.create_index("ix_wallet_activity_wallet_id", "wallet_activity", ["wallet_id"], unique=False)
    op.create_index("ix_wallet_activity_chain", "wallet_activity", ["chain"], unique=False)
    op.create_index("ix_wallet_activity_tx_hash", "wallet_activity", ["tx_hash"], unique=False)

    op.create_table(
        "wallet_scores",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("wallet_id", sa.Integer(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False),
        sa.Column("explanation", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["wallet_id"], ["wallets.id"], ),
    )
    op.create_index("ix_wallet_scores_wallet_id", "wallet_scores", ["wallet_id"], unique=False)

    op.create_table(
        "signals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("wallet_id", sa.Integer(), nullable=False),
        sa.Column("signal_type", sa.String(), nullable=False),
        sa.Column("score", sa.Float(), nullable=False, server_default=sa.text("0")),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("explanation", sa.String(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.ForeignKeyConstraint(["wallet_id"], ["wallets.id"], ),
    )
    op.create_index("ix_signals_wallet_id", "signals", ["wallet_id"], unique=False)

    op.create_table(
        "backtest_runs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("strategy_name", sa.String(), nullable=False),
        sa.Column("params", sa.JSON(), nullable=False),
        sa.Column("metrics", sa.JSON(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_backtest_runs_id", "backtest_runs", ["id"], unique=False)

    op.create_table(
        "paper_trades",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("strategy_name", sa.String(), nullable=False),
        sa.Column("side", sa.String(), nullable=False),
        sa.Column("quantity", sa.Float(), nullable=False),
        sa.Column("price", sa.Float(), nullable=True),
        sa.Column("status", sa.String(), nullable=False, server_default=sa.text("'filled'")),
        sa.Column("extra", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()")),
    )
    op.create_index("ix_paper_trades_id", "paper_trades", ["id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_paper_trades_id", table_name="paper_trades")
    op.drop_table("paper_trades")

    op.drop_index("ix_backtest_runs_id", table_name="backtest_runs")
    op.drop_table("backtest_runs")

    op.drop_index("ix_signals_wallet_id", table_name="signals")
    op.drop_table("signals")

    op.drop_index("ix_wallet_scores_wallet_id", table_name="wallet_scores")
    op.drop_table("wallet_scores")

    op.drop_index("ix_wallet_activity_tx_hash", table_name="wallet_activity")
    op.drop_index("ix_wallet_activity_chain", table_name="wallet_activity")
    op.drop_index("ix_wallet_activity_wallet_id", table_name="wallet_activity")
    op.drop_table("wallet_activity")

    op.drop_index("ix_wallets_address", table_name="wallets")
    op.drop_index("ix_wallets_chain", table_name="wallets")
    op.drop_table("wallets")
