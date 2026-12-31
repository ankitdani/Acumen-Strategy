from fastapi import FastAPI

from . import imports


def create_app(db_path="ledger.db") -> FastAPI:
    app = FastAPI(title="Tenant Ledger")
    app.include_router(imports.router)
    return app