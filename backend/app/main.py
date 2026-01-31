from fastapi import FastAPI
from app.routes import price_routes, voice_routes

app = FastAPI(title="FPO Voice BI - V2")

app.include_router(price_routes.router, prefix="/prices")
app.include_router(voice_routes.router, prefix="/voice")

@app.get("/")
def root():
    return {"status": "Backend V2 running"}
