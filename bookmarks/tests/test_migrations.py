
from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class CreateMissingProfilesMigrationTests(TransactionTestCase):

    migrate_from = ("bookmarks", "0002_profile")
    migrate_to = ("bookmarks", "0003_create_missing_profiles")

    def setUp(self):
        super().setUp()

        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_from])

        old_apps = executor.loader.project_state(
            [self.migrate_from]
        ).apps

        User = old_apps.get_model(
            *settings.AUTH_USER_MODEL.split(".")
        )

        # Create a user before the data migration.
        # At this migration state, the user has no profile.
        self.user_id = User.objects.create(
            username="legacy_user",
            password="testpass123",
        ).pk

        # Apply the migration being tested.
        executor = MigrationExecutor(connection)
        executor.migrate([self.migrate_to])

        self.apps = executor.loader.project_state(
            [self.migrate_to]
        ).apps

    def tearDown(self):
        # Restore the database to the latest migration state.
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())

        super().tearDown()

    def test_existing_user_gets_profile(self):
        Profile = self.apps.get_model("bookmarks", "Profile")

        self.assertTrue(
            Profile.objects.filter(user_id=self.user_id).exists()
        )
