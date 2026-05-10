from sqlalchemy.orm import Session
from models import BusinessEvent, FinancialVoucher, Budget
from schemas import BusinessEventCreate, FinancialVoucherCreate
from datetime import datetime
import uuid
import json
import os
from sqlalchemy import func


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VOUCHER_CONFIG_FILE = os.path.join(BASE_DIR, "voucher_config.json")

EVENT_TYPE_LABELS = {
    "领料单": "领料",
    "采购单": "采购",
    "销售单": "销售",
    "费用报销": "报销",
}


def load_voucher_config():
    if os.path.exists(VOUCHER_CONFIG_FILE):
        try:
            with open(VOUCHER_CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载配置文件失败: {e}")
    default_config = {
        "debit": {"account_code": "5401", "account_name": "生产成本"},
        "credit": {"account_code": "1403", "account_name": "原材料"}
    }
    save_voucher_config(default_config)
    return default_config


def save_voucher_config(config):
    try:
        os.makedirs(os.path.dirname(VOUCHER_CONFIG_FILE), exist_ok=True)
        with open(VOUCHER_CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        return True, "配置保存成功"
    except PermissionError:
        return False, f"权限不足，无法写入配置文件: {VOUCHER_CONFIG_FILE}"
    except Exception as e:
        return False, f"保存配置失败: {e}"


def check_budget_available(db: Session, amount: float):
    budget = db.query(Budget).order_by(Budget.created_at.desc()).first()
    if not budget:
        return True, "未设置预算，默认允许通过"

    total_budget = budget.total_budget
    used_amount = db.query(func.sum(FinancialVoucher.debit_amount)).scalar() or 0
    remaining = total_budget - used_amount

    if amount > remaining:
        return False, f"预算不足：申请金额 {amount:.2f} 元，超过剩余预算 {remaining:.2f} 元"

    return True, "预算充足"


def generate_document_no():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = str(uuid.uuid4().hex)[:6].upper()
    return f"LLD-{timestamp}-{random_str}"


def generate_voucher_no():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = str(uuid.uuid4().hex)[:6].upper()
    return f"PZ-{timestamp}-{random_str}"


def get_business_event(db: Session, event_id: int):
    return db.query(BusinessEvent).filter(BusinessEvent.id == event_id).first()


def get_business_event_by_document_no(db: Session, document_no: str):
    return db.query(BusinessEvent).filter(BusinessEvent.document_no == document_no).first()


def get_business_events(db: Session, skip: int = 0, limit: int = 100):
    return db.query(BusinessEvent).offset(skip).limit(limit).all()


def create_business_event(db: Session, event: BusinessEventCreate):
    budget_ok, message = check_budget_available(db, event.total_amount)
    if not budget_ok:
        raise ValueError(message)

    try:
        db_event = BusinessEvent(
            event_type=event.event_type,
            document_no=event.document_no,
            department=event.department,
            material_code=event.material_code,
            material_name=event.material_name,
            quantity=event.quantity,
            unit_price=event.unit_price,
            total_amount=event.total_amount,
            event_date=event.event_date,
            remarks=event.remarks
        )
        db.add(db_event)
        db.flush()
        
        voucher_config = load_voucher_config()
        action_label = EVENT_TYPE_LABELS.get(db_event.event_type, db_event.event_type)
        summary_text = f"{action_label}：{db_event.material_name}"
        
        voucher1 = FinancialVoucher(
            voucher_no=generate_voucher_no(),
            business_event_id=db_event.id,
            account_code=voucher_config["debit"]["account_code"],
            account_name=voucher_config["debit"]["account_name"],
            debit_amount=db_event.total_amount,
            credit_amount=0.0,
            voucher_date=db_event.event_date,
            summary=summary_text
        )
        voucher2 = FinancialVoucher(
            voucher_no=generate_voucher_no(),
            business_event_id=db_event.id,
            account_code=voucher_config["credit"]["account_code"],
            account_name=voucher_config["credit"]["account_name"],
            debit_amount=0.0,
            credit_amount=db_event.total_amount,
            voucher_date=db_event.event_date,
            summary=summary_text
        )
        db.add(voucher1)
        db.add(voucher2)
        
        db.commit()
        db.refresh(db_event)
        
        return db_event
    except Exception as e:
        db.rollback()
        raise e


def delete_business_event(db: Session, event_id: int):
    db_event = get_business_event(db, event_id)
    if db_event:
        db.delete(db_event)
        db.commit()
        return True
    return False


def get_financial_voucher(db: Session, voucher_id: int):
    return db.query(FinancialVoucher).filter(FinancialVoucher.id == voucher_id).first()


def get_financial_vouchers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(FinancialVoucher).offset(skip).limit(limit).all()


def get_vouchers_by_event_id(db: Session, event_id: int):
    return db.query(FinancialVoucher).filter(FinancialVoucher.business_event_id == event_id).all()


def get_budget(db: Session):
    return db.query(Budget).order_by(Budget.created_at.desc()).first()


def create_budget(db: Session, department: str, fiscal_year: int, fiscal_period: int, total_budget: float):
    budget = Budget(
        department=department,
        fiscal_year=fiscal_year,
        fiscal_period=fiscal_period,
        total_budget=total_budget
    )
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return budget
