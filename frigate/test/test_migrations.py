"""Tests for the database migrations."""

import os
import tempfile
import unittest

from peewee_migrate import Router
from playhouse.sqlite_ext import SqliteExtDatabase

MIGRATE_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "migrations")


class TestMigrations(unittest.TestCase):
    def test_pending_migration_after_applied_ones(self):
        """Startup with some migrations applied and one pending replays the
        applied ones against a mocked database; that must not fail."""
        with tempfile.TemporaryDirectory() as tmp:
            db = SqliteExtDatabase(os.path.join(tmp, "frigate.db"))
            router = Router(db, migrate_dir=MIGRATE_DIR)
            names = router.todo
            router.run(names[-2])

            # a fresh router, like a restart on a new image
            Router(db, migrate_dir=MIGRATE_DIR).run()

            done = [m.name for m in Router(db, migrate_dir=MIGRATE_DIR).model.select()]
            self.assertEqual(done[-1], names[-1])
            db.close()


if __name__ == "__main__":
    unittest.main()
