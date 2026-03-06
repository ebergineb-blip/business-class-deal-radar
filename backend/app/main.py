from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    routes_deals,
    routes_routes,
    routes_history,
    routes_scan,
    routes_airports,
    routes_holiday,
    routes_saved,
)
from app.database.seed_airports import seed_airports
from app.database.seed_sample_deals import ensure_sample_deals
from app.database.session import Base, SessionLocal, engine


def create_app() -> FastAPI:
    app = FastAPI(title="Business Class Deal Radar")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_airports(db)
        ensure_sample_deals(db)
    finally:
        db.close()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(routes_deals.router)
    app.include_router(routes_routes.router)
    app.include_router(routes_history.router)
    app.include_router(routes_scan.router)
    app.include_router(routes_airports.router)
    app.include_router(routes_holiday.router)
    app.include_router(routes_saved.router)

    @app.get("/")
    def root():
        return {"status": "ok", "service": "backend"}

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()

