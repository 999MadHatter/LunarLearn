"""Auto-migrate before sessions when tables are missing."""
from .db_boot import ensure_db, needs_migrate


class EnsureMigratedMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        try:
            if needs_migrate():
                ensure_db()
        except Exception as e:
            print(f'[subject] middleware migrate error: {e}')
        return self.get_response(request)
