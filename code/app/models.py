from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
from typing import Optional

Base = declarative_base()

# Class Entity
class Company(Base):
    __tablename__ = "companies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    tagline = Column(String)
    description = Column(Text)
    industry = Column(String)
    founded_year = Column(Integer)
    employee_count = Column(Integer)
    headquarters = Column(String)
    website_url = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
    # Relationship with products
    products = relationship("Product", back_populates="company", cascade="all, delete-orphan")
    
# Product Entity
class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String)
    target_audience = Column(String)
    key_features = Column(Text)
    pricing_model = Column(String)
    company_id = Column(Integer, ForeignKey("companies.id"))
    created_at = Column(DateTime, default=datetime.utcnow, nullable=True)
    # Relationship with company
    company = relationship("Company", back_populates="products")
