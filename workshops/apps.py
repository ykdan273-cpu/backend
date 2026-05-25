from django.apps import AppConfig


class WorkshopsConfig(AppConfig):
    name = 'workshops'

    def ready(self):
        from . import signals  # noqa: F401
