from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.routes import (
    auth_router, products_router, sales_router,
    expenses_router, dashboard_router, reports_router
)

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DBI - Danindia Business Intelligence",
    description="Business Management System for Small and Medium Businesses",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(products_router)
app.include_router(sales_router)
app.include_router(expenses_router)
app.include_router(dashboard_router)
app.include_router(reports_router)

@app.get("/")
def root():
    return {
        "message": "Welcome to DBI - Danindia Business Intelligence",
        "version": "1.0.0",
        "docs": "/docs",
        "company": "DANINDIA GROUP LTD"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}