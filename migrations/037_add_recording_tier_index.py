"""Peewee migrations -- 037_add_recording_tier_index.py.

Partial index over recordings still on local disk. Every tiering pass looks
for unuploaded segments, sums local size, and picks the oldest mirrored
segments to evict; without it each of those scans the whole table (tens of
seconds on a large database, every minute). Evicted rows drop out of the
index, so it stays the size of the local window.
"""

import peewee as pw

SQL = pw.SQL


def migrate(migrator, database, fake=False, **kwargs):
    migrator.sql(
        'CREATE INDEX IF NOT EXISTS "recordings_tier_local" '
        'ON "recordings" ("start_time", "segment_size") WHERE "evicted" = 0'
    )


def rollback(migrator, database, fake=False, **kwargs):
    migrator.sql('DROP INDEX IF EXISTS "recordings_tier_local"')
