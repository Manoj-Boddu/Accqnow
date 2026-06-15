from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Importing the signals module here ensures the receivers
        # are connected as soon as the app registry is ready.
        import core.signals  # noqa: F401
