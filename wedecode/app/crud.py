from sqlalchemy.orm import Session
from . import models, schemas

# -------- Company CRUD --------

def create_company(db: Session, company: schemas.CompanyCreate):
    existing_company = (
        db.query(models.Company)
        .filter(models.Company.name == company.name)
        .first()
    )

    if existing_company:
        return existing_company

    db_company = models.Company(**company.dict())
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company


def get_companies(db: Session, skip: int = 0, limit: int = 10):
    return (
        db.query(models.Company)
        .order_by(models.Company.id.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_company_count(db: Session):
    return db.query(models.Company).count()


def get_company(db: Session, company_id: int):
    return (
        db.query(models.Company)
        .filter(models.Company.id == company_id)
        .first()
    )


def delete_company(db: Session, company_id: int):
    company = get_company(db, company_id)
    if company:
        db.delete(company)
        db.commit()
    return company


# -------- Product CRUD --------

def create_product(db: Session, product: schemas.ProductCreate):
    existing_product = (
        db.query(models.Product)
        .filter(
            models.Product.name == product.name,
            models.Product.company_id == product.company_id
        )
        .first()
    )

    if existing_product:
        return existing_product

    db_product = models.Product(**product.dict())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product
