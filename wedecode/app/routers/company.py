from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from typing import List
import json
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc
from app import crud, schemas, models
from app.database import get_db
import sqlalchemy.exc # For database-specific errors

router = APIRouter(prefix="/companies", tags=["companies"])

@router.post("/load-data")
def load_data(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        content = file.file.read().decode()
        data = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON file format")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")

    created = 0
    try:
        for company_data in data.get("companies", []):
            # Check for existing data if uniqueness is required
            company = schemas.CompanyCreate(**company_data)
            db_company = crud.create_company(db, company)

            for product_data in company_data.get("products", []):
                product = schemas.ProductCreate(
                    company_id=db_company.id,
                    **product_data
                )
                crud.create_product(db, product)

            created += 1
        return {"message": f"Processed {created} companies (no duplicates)"}
    except Exception as e:
        db.rollback() # Important: undo changes if one entry fails
        raise HTTPException(status_code=500, detail=f"Database load error: {str(e)}")


@router.get("/", response_model=schemas.CompanyList)
def read_companies(page: int = 1, db: Session = Depends(get_db)):
    try:
        page_size = 1
        total = crud.get_company_count(db)
        total_pages = (total + page_size - 1) // page_size

        if page < 1:
            raise HTTPException(status_code=400, detail="Page must be >= 1")

        if page > total_pages and total_pages != 0:
            return schemas.CompanyList(
                companies=[],
                total_pages=total_pages,
                current_page=page,
                total_companies=total
            )

        skip = (page - 1) * page_size
        companies = crud.get_companies(db, skip=skip, limit=page_size)

        return schemas.CompanyList(
            companies=companies,
            total_pages=total_pages,
            current_page=page,
            total_companies=total
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error during pagination")

@router.get("/{company_id}", response_model=schemas.Company)
def read_company(company_id: int, db: Session = Depends(get_db)):
    """Get single company with all products"""
    try:
        company = db.query(models.Company).options(joinedload(models.Company.products)).filter(
            models.Company.id == company_id
        ).first()
        
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")
        return company
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error fetching company details")

@router.post("/", response_model=schemas.Company, status_code=status.HTTP_201_CREATED)
def create_company(company: schemas.CompanyCreate, db: Session = Depends(get_db)):
    """Create new company"""
    try:
        return crud.create_company(db, company)
    except sqlalchemy.exc.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Company with this data already exists")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not create company")

@router.put("/{company_id}", response_model=schemas.Company)
def update_company(company_id: int, company_update: schemas.CompanyCreate, db: Session = Depends(get_db)):
    """Update existing company"""
    try:
        company = crud.update_company(db, company_id, company_update)
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")
        return company
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error updating company")

@router.delete("/{company_id}", response_model=dict)
def delete_company(company_id: int, db: Session = Depends(get_db)):
    """Delete company and all its products"""
    try:
        company = crud.delete_company(db, company_id)
        if not company:
            raise HTTPException(status_code=404, detail="Company not found")
        return {"message": "Company and all products deleted"}
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error deleting company")