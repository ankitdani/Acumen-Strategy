from fastapi import FastAPI

from . import clients, imports


def create_app(db_path="ledger.db") -> FastAPI:
    """Build the API backed by the SQLite file at db_path."""
    app = FastAPI(title="Tenant Ledger")
    app.state.db_path = db_path
    app.include_router(imports.router)
    app.include_router(clients.router)
    return app