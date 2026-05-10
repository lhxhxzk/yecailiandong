from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base


class BusinessEvent(Base):
    __tablename__ = "business_events"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, default="领料单")
    document_no = Column(String(100), unique=True, nullable=False, index=True)
    department = Column(String(100), nullable=False)
    material_code = Column(String(50), nullable=False)
    material_name = Column(String(100), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    event_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    remarks = Column(Text, nullable=True)
    
    vouchers = relationship("FinancialVoucher", back_populates="business_event", cascade="all, delete-orphan")


class FinancialVoucher(Base):
    __tablename__ = "financial_vouchers"
    
    id = Column(Integer, primary_key=True, index=True)
    voucher_no = Column(String(100), unique=True, nullable=False, index=True)
    business_event_id = Column(Integer, ForeignKey("business_events.id"), nullable=False)
    account_code = Column(String(50), nullable=False)
    account_name = Column(String(100), nullable=False)
    debit_amount = Column(Float, default=0.0)
    credit_amount = Column(Float, default=0.0)
    voucher_date = Column(DateTime, nullable=False, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    summary = Column(Text, nullable=True)
    
    business_event = relationship("BusinessEvent", back_populates="vouchers")


class Budget(Base):
    __tablename__ = "budgets"
    
    id = Column(Integer, primary_key=True, index=True)
    department = Column(String(100), nullable=False)
    fiscal_year = Column(Integer, nullable=False)
    fiscal_period = Column(Integer, nullable=False)
    total_budget = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
