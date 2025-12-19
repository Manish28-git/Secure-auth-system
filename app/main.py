from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from app.db.base import Base
from app.db.session import engine
from app.api import auth, mfa, audit

# create tables (dev convenience)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Secure Auth Demo - Minimal")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# temporarily we will not have auth/mfa/audit routers yet; keep import safe
try:
    app.include_router(auth.router)
    app.include_router(mfa.router)
    app.include_router(audit.router)
except Exception:
    pass

@app.get("/")
def root():
    return {"ok": True, "msg": "Secure Auth Demo"}
