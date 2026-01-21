from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import crud, schemas
from app.database import get_db
import sqlalchemy.exc

router = APIRouter(prefix="/products", tags=["products"])

@router.get("/", response_model=list[schemas.Product])
def read_products(db: Session = Depends(get_db)):
    try:
        return crud.get_products(db)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Error retrieving products")

@router.get("/{product_id}", response_model=schemas.Product)
def read_product(product_id: int, db: Session = Depends(get_db)):
    try:
        product = crud.get_product(db, product_id=product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/", response_model=schemas.Product, status_code=status.HTTP_201_CREATED)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_product(db, product)
    except sqlalchemy.exc.IntegrityError:
        db.rollback()
        # This usually happens if the company_id provided doesn't exist
        raise HTTPException(status_code=400, detail="Integrity error: Ensure the company_id exists")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Could not create product: {str(e)}")

@router.put("/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product_update: schemas.ProductCreate, db: Session = Depends(get_db)):
    try:
        product = crud.update_product(db, product_id, product_update)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except sqlalchemy.exc.IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Update failed: Invalid company_id reference")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error updating product")

@router.delete("/{product_id}", response_model=dict)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    try:
        product = crud.delete_product(db, product_id=product_id)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return {"message": "Product deleted"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Error deleting product")