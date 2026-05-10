from pydantic import BaseModel
from typing import List, Optional, Dict
from datetime import datetime


class BusinessEventBase(BaseModel):
    event_type: str = "领料单"
    document_no: str
    department: str
    material_code: str
    material_name: str
    quantity: float
    unit_price: float
    total_amount: float
    event_date: datetime
    remarks: Optional[str] = None


class BusinessEventCreate(BusinessEventBase):
    pass


class BusinessEvent(BusinessEventBase):
    id: int
    created_at: datetime
    vouchers: List["FinancialVoucher"] = []
    
    class Config:
        from_attributes = True


class FinancialVoucherBase(BaseModel):
    voucher_no: str
    account_code: str
    account_name: str
    debit_amount: float = 0.0
    credit_amount: float = 0.0
    voucher_date: datetime
    summary: Optional[str] = None


class FinancialVoucherCreate(FinancialVoucherBase):
    business_event_id: int


class FinancialVoucher(FinancialVoucherBase):
    id: int
    business_event_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class BudgetBase(BaseModel):
    department: str
    fiscal_year: int
    fiscal_period: int
    total_budget: float


class BudgetCreate(BudgetBase):
    pass


class Budget(BudgetBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class VoucherConfig(BaseModel):
    debit: Dict[str, str]
    credit: Dict[str, str]


BusinessEvent.update_forward_refs()
