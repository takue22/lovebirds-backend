from fastapi import FastAPI
from app.api.v1 import auth, couples, messages, games, packs, billing, admin
app = FastAPI(
    title="LoveBirds API",
    version="1.0.0"
)

# Mount routers
app.include_router(auth.router, prefix="/api/v1/auth")
app.include_router(couples.router, prefix="/api/v1/couples")
app.include_router(messages.router, prefix="/api/v1/messages")
app.include_router(packs.router, prefix="/api/v1/packs")
app.include_router(billing.router, prefix="/api/v1/billing")
app.include_router(games.router, prefix="/api/v1/games")
app.include_router(admin.router, prefix="/api/v1/admin")

# Health check route
@app.get("/api/v1/health")
def health():
    return {"status": "ok"}