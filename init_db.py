from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Budget, BusinessEvent, FinancialVoucher
from datetime import datetime, timedelta

DATABASE_URL = "sqlite:///./budget_control.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        if db.query(Budget).count() == 0:
            budget = Budget(
                department="生产部",
                fiscal_year=2024,
                fiscal_period=12,
                total_budget=1000000.00
            )
            db.add(budget)
            db.commit()
        
        if db.query(BusinessEvent).count() == 0:
            event1 = BusinessEvent(
                event_type="领料单",
                document_no="LL202412001",
                department="生产部",
                material_code="MAT001",
                material_name="钢材A3",
                quantity=100.0,
                unit_price=500.0,
                total_amount=50000.0,
                event_date=datetime.utcnow() - timedelta(days=5),
                remarks="生产订单PO-001"
            )
            event2 = BusinessEvent(
                event_type="领料单",
                document_no="LL202412002",
                department="生产部",
                material_code="MAT002",
                material_name="铝材6061",
                quantity=50.0,
                unit_price=800.0,
                total_amount=40000.0,
                event_date=datetime.utcnow() - timedelta(days=4),
                remarks="生产订单PO-002"
            )
            event3 = BusinessEvent(
                event_type="领料单",
                document_no="LL202412003",
                department="生产部",
                material_code="MAT003",
                material_name="塑料原料PP",
                quantity=200.0,
                unit_price=200.0,
                total_amount=40000.0,
                event_date=datetime.utcnow() - timedelta(days=3),
                remarks="生产订单PO-003"
            )
            event4 = BusinessEvent(
                event_type="领料单",
                document_no="LL202412004",
                department="生产部",
                material_code="MAT004",
                material_name="铜材",
                quantity=30.0,
                unit_price=1500.0,
                total_amount=45000.0,
                event_date=datetime.utcnow() - timedelta(days=2),
                remarks="生产订单PO-004"
            )
            event5 = BusinessEvent(
                event_type="领料单",
                document_no="LL202412005",
                department="生产部",
                material_code="MAT005",
                material_name="润滑油",
                quantity=50.0,
                unit_price=300.0,
                total_amount=15000.0,
                event_date=datetime.utcnow() - timedelta(days=1),
                remarks="设备维护"
            )
            
            db.add_all([event1, event2, event3, event4, event5])
            db.commit()
            
            voucher1 = FinancialVoucher(
                voucher_no="PZ202412001",
                business_event_id=event1.id,
                account_code="500101",
                account_name="生产成本-原材料",
                debit_amount=50000.0,
                credit_amount=0.0,
                voucher_date=datetime.utcnow() - timedelta(days=5),
                summary="生产订单PO-001领料"
            )
            voucher2 = FinancialVoucher(
                voucher_no="PZ202412002",
                business_event_id=event2.id,
                account_code="500101",
                account_name="生产成本-原材料",
                debit_amount=40000.0,
                credit_amount=0.0,
                voucher_date=datetime.utcnow() - timedelta(days=4),
                summary="生产订单PO-002领料"
            )
            voucher3 = FinancialVoucher(
                voucher_no="PZ202412003",
                business_event_id=event3.id,
                account_code="500101",
                account_name="生产成本-原材料",
                debit_amount=40000.0,
                credit_amount=0.0,
                voucher_date=datetime.utcnow() - timedelta(days=3),
                summary="生产订单PO-003领料"
            )
            voucher4 = FinancialVoucher(
                voucher_no="PZ202412004",
                business_event_id=event4.id,
                account_code="500101",
                account_name="生产成本-原材料",
                debit_amount=45000.0,
                credit_amount=0.0,
                voucher_date=datetime.utcnow() - timedelta(days=2),
                summary="生产订单PO-004领料"
            )
            voucher5 = FinancialVoucher(
                voucher_no="PZ202412005",
                business_event_id=event5.id,
                account_code="510103",
                account_name="制造费用-机物料消耗",
                debit_amount=15000.0,
                credit_amount=0.0,
                voucher_date=datetime.utcnow() - timedelta(days=1),
                summary="设备维护用油"
            )
            
            db.add_all([voucher1, voucher2, voucher3, voucher4, voucher5])
            db.commit()
        
        print("数据库初始化完成！")
        print(f"- 预算总额: 1,000,000.00 元")
        print(f"- 业务事件: 5 条")
        print(f"- 财务凭证: 5 条")
        
    except Exception as e:
        print(f"初始化数据库时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
