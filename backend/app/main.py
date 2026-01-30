from fastapi import FastAPI
from app.routes.price_routes import router as price_router
from app.routes.voice_routes import router as voice_router

app = FastAPI(title="FPO Voice BI System")

app.include_router(price_router)
app.include_router(voice_router)