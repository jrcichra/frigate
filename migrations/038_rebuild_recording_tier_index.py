"""Peewee migrations -- 038_rebuild_recording_tier_index.py.

Reshape the tiering indexes for the SQLite bundled with Frigate (3.37), which
cannot read a partial index's WHERE columns from the index itself:

- recordings_tier_local carries evicted as a column, so the local size sum is
  answered from the index without a table lookup per local segment
- recordings_tier_pending holds only segments not yet uploaded, so the upload
  pass seeks them directly instead of walking every local segment
"""

import peewee as pw

SQL = pw.SQL


def migrate(migrator, database, fake=False, **kwargs):
    migrator.sql('DROP INDEX IF EXISTS "recordings_tier_local"')
    migrator.sql(
        'CREATE INDEX "recordings_tier_local" '
        'ON "recordings" ("start_time", "segment_size", "evicted") '
        'WHERE "evicted" = 0'
    )
    migrator.sql(
        'CREATE INDEX IF NOT EXISTS "recordings_tier_pending" '
        'ON "recordings" ("start_time") WHERE "s3_key" IS NULL AND "evicted" = 0'
    )


def rollback(migrator, database, fake=False, **kwargs):
    migrator.sql('DROP INDEX IF EXISTS "recordings_tier_pending"')
