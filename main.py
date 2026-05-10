from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import engine, get_db
from models import Base
import models
import schemas
import crud
from typing import List

Base.metadata.create_all(bind=engine)

app = FastAPI(title="制造业业财联动实时预算控制系统", version="1.0")


@app.post("/business-events/", response_model=schemas.BusinessEvent, tags=["业务事件"])
def create_business_event(event: schemas.BusinessEventCreate, db: Session = Depends(get_db)):
    db_event = crud.get_business_event_by_document_no(db, document_no=event.document_no)
    if db_event:
        raise HTTPException(status_code=400, detail="单据编号已存在")
    try:
        return crud.create_business_event(db=db, event=event)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/business-events/", response_model=List[schemas.BusinessEvent], tags=["业务事件"])
def read_business_events(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    events = crud.get_business_events(db, skip=skip, limit=limit)
    return events


@app.get("/business-events/{event_id}", response_model=schemas.BusinessEvent, tags=["业务事件"])
def read_business_event(event_id: int, db: Session = Depends(get_db)):
    db_event = crud.get_business_event(db, event_id=event_id)
    if db_event is None:
        raise HTTPException(status_code=404, detail="业务事件不存在")
    return db_event


@app.delete("/business-events/{event_id}", tags=["业务事件"])
def delete_business_event(event_id: int, db: Session = Depends(get_db)):
    success = crud.delete_business_event(db, event_id=event_id)
    if not success:
        raise HTTPException(status_code=404, detail="业务事件不存在")
    return {"message": "删除成功"}


@app.get("/financial-vouchers/", response_model=List[schemas.FinancialVoucher], tags=["财务凭证"])
def read_financial_vouchers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    vouchers = crud.get_financial_vouchers(db, skip=skip, limit=limit)
    return vouchers


@app.get("/business-events/{event_id}/vouchers", response_model=List[schemas.FinancialVoucher], tags=["财务凭证"])
def read_vouchers_by_event(event_id: int, db: Session = Depends(get_db)):
    vouchers = crud.get_vouchers_by_event_id(db, event_id=event_id)
    return vouchers


@app.post("/budgets/", response_model=schemas.Budget, tags=["预算管理"])
def create_budget(budget: schemas.BudgetCreate, db: Session = Depends(get_db)):
    return crud.create_budget(
        db=db,
        department=budget.department,
        fiscal_year=budget.fiscal_year,
        fiscal_period=budget.fiscal_period,
        total_budget=budget.total_budget
    )


@app.get("/budgets/", response_model=schemas.Budget, tags=["预算管理"])
def read_budget(db: Session = Depends(get_db)):
    budget = crud.get_budget(db)
    if budget is None:
        raise HTTPException(status_code=404, detail="未设置预算")
    return budget


@app.get("/voucher-config/", response_model=schemas.VoucherConfig, tags=["凭证配置"])
def get_voucher_config():
    return crud.load_voucher_config()


@app.put("/voucher-config/", response_model=schemas.VoucherConfig, tags=["凭证配置"])
def update_voucher_config(config: schemas.VoucherConfig):
    crud.save_voucher_config(config.dict())
    return config


@app.get("/", tags=["系统"])
def read_root():
    return {"message": "欢迎使用制造业业财联动实时预算控制系统", "docs": "/docs"}
