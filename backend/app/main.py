from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.endpoints import auth, users, revenue, sponsorships, affiliates, merchandise, memberships, financial, dashboard

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(users.router, prefix=f"{settings.API_V1_STR}/users", tags=["users"])
app.include_router(dashboard.router, prefix=f"{settings.API_V1_STR}/dashboard", tags=["dashboard"])
app.include_router(revenue.router, prefix=f"{settings.API_V1_STR}/revenue", tags=["revenue"])
app.include_router(sponsorships.router, prefix=f"{settings.API_V1_STR}/sponsorships", tags=["sponsorships"])
app.include_router(affiliates.router, prefix=f"{settings.API_V1_STR}/affiliates", tags=["affiliates"])
app.include_router(merchandise.router, prefix=f"{settings.API_V1_STR}/merchandise", tags=["merchandise"])
app.include_router(memberships.router, prefix=f"{settings.API_V1_STR}/memberships", tags=["memberships"])
app.include_router(financial.router, prefix=f"{settings.API_V1_STR}/financial", tags=["financial"])


@app.get("/")
async def root():
    return {
        "message": "Creator Revenue Tracker API",
        "version": settings.VERSION,
        "docs": f"{settings.API_V1_STR}/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
