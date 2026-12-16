"""Safe, idempotent migration to convert naive TIMESTAMP columns to TIMESTAMPTZ (UTC).

Preserves all existing records by interpreting existing naive timestamps as UTC
(`USING <col> AT TIME ZONE 'UTC'`). Safe to run multiple times.

Usage (from backend/):
    python -m migrations.migrate_timestamps_to_timestamptz
"""

import asyncio
from sqlalchemy import text
from app.core.database import engine

TIMESTAMP_COLUMNS: list[tuple[str, str]] = [
    ("users", "created_at"),
    ("users", "updated_at"),
    ("reports", "created_at"),
    ("reports", "updated_at"),
    ("reports", "resolved_at"),
    ("ai_analyses", "created_at"),
    ("authority_notes", "created_at"),
    ("report_status_history", "created_at"),
]


async def migrate_timestamps_to_timestamptz() -> list[str]:
    """Convert any 'timestamp without time zone' columns to TIMESTAMPTZ as UTC."""
    if engine.dialect.name != "postgresql":
        return []

    migrated: list[str] = []
    async with engine.begin() as conn:
        for table_name, column_name in TIMESTAMP_COLUMNS:
            result = await conn.execute(
                text(
                    """
                    SELECT data_type
                    FROM information_schema.columns
                    WHERE table_schema = 'public'
                      AND table_name = :table_name
                      AND column_name = :column_name
                    """
                ),
                {"table_name": table_name, "column_name": column_name},
            )
            data_type = result.scalar_one_or_none()
            if data_type == "timestamp without time zone":
                await conn.execute(
                    text(
                        f'ALTER TABLE "{table_name}" '
                        f'ALTER COLUMN "{column_name}" TYPE TIMESTAMPTZ '
                        f'USING "{column_name}" AT TIME ZONE \'UTC\''
                    )
                )
                migrated.append(f"{table_name}.{column_name}")
    return migrated


async def _main() -> None:
    migrated = await migrate_timestamps_to_timestamptz()
    if migrated:
        print(f"Migrated columns to TIMESTAMPTZ (UTC): {', '.join(migrated)}")
    else:
        print("No naive timestamp columns found; database is already up to date.")
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(_main())
