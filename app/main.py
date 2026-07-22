from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models.user import Role, User
from app.routers import admin, auth, employee
from app.services.auth_service import hash_password


def _seed_admin(db: Session) -> None:
    """Create a default admin account if no users exist."""
    if db.query(User).first() is not None:
        return
    admin_user = User(
        username="admin",
        email="admin@company.com",
        hashed_password=hash_password("admin123"),
        role=Role.ADMIN,
    )
    db.add(admin_user)
    db.commit()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        _seed_admin(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="HR Document Intelligence Platform",
    description="Semantic search over HR documents with role-based access control",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(employee.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
