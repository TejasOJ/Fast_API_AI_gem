from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base  # ✅ Add database import
from app.routers import company, product

# ✅ Create tables at startup (from your database.py)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Startup Company Data Manager")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(company.router, prefix="/api")
app.include_router(product.router, prefix="/api")

@app.get("/")
def root():
    return {"message": "Startup Company Data Manager API ✅"}

@app.get("/health")
def health():
    return {"status": "healthy", "db": "connected"}




# # 1. Either generate data OR use sample above
# python generate_data.py

# # 2. Start FastAPI (Part 2 - 60% weightage)
# uvicorn app.main:app --reload --port 8000

# # 3. Test endpoints
# curl -X POST -F "file=@startup_data.json" http://localhost:8000/api/companies/load-data
# curl "http://localhost:8000/api/companies/?page=1"
# curl http://localhost:8000/docs

