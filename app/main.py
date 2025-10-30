from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import engine
from . import models
from .routes import users, transactions

app = FastAPI(title="Expense Tracker API", version="1.0.0")

# Ensure database tables are created on application startup
@app.on_event("startup")
def on_startup():
	models.Base.metadata.create_all(bind=engine)

# Configure CORS - More permissive for development
app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],  # Allow all origins for development
	allow_credentials=False,  # Set to False when allowing all origins
	allow_methods=["*"],
	allow_headers=["*"],
)

# Include routers
app.include_router(users.router)
app.include_router(transactions.router)

@app.get("/")
def read_root():
	return {"message": "Expense Tracker API is running!"}

@app.get("/health")
def health_check():
	return {"status": "healthy"}
