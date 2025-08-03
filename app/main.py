from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv
from app.models.database import connect_to_mongodb, close_mongodb_connection
from app.routers import plagiarism
from contextlib import asynccontextmanager

os.makedirs("uploads", exist_ok=True)
load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongodb()
    print("Connected to MongoDB")
    
    yield 
    
    await close_mongodb_connection()
    print("MongoDB connection closed")


app = FastAPI(
    title="CopyCase: Plagiarism Detection API",
    description="An API for detecting plagiarism in text documents",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],  
    allow_headers=["*"], 
)

app.include_router(plagiarism.router)

@app.get("/")
async def root():
    return {
        "message": "Welcome to CopyCase Plagiarism Detection API",
        "docs": "/docs",
        "status": "online"
    }

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)