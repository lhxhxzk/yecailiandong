import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
import os
import crud, schemas

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'budget_control.db')}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

from models import Budget, BusinessEvent, FinancialVoucher

ACCOUNT_MAPPING = {
    "1001": "库存现金",
    "1002": "银行存款",
    "1122": "应收账款",
    "1403": "原材料",
    "1405": "库存商品",
    "1601": "固定资产",
    "2001": "短期借款",
    "2202": "应付账款",
    "2211": "应付职工薪酬",
    "2221": "应交税费",
    "4001": "实收资本",
    "5001": "生产成本",
    "5101": "制造费用",
    "5401": "生产成本",
    "6001": "主营业务收入",
    "6401": "主营业务成本",
    "6601": "销售费用",
    "6602": "管理费用",
    "6603": "财务费用",
}

NAME_TO_CODE_MAPPING = {v: k for k, v in ACCOUNT_MAPPING.items()}

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

db = next(get_db())

def get_budget_data(db):
    budget = db.query(Budget).order_by(Budget.created_at.desc()).first()
    if not budget:
        return {"total": 1000000, "used": 198000, "remaining": 802000, "percentage": 19.8, "department": "测试部", "fiscal_year": "2024", "fiscal_period": "1"}
    total_budget = budget.total_budget
    used_amount = db.query(func.sum(FinancialVoucher.debit_amount)).scalar() or 0
    remaining = total_budget - used_amount
    percentage = (used_amount / total_budget * 100) if total_budget > 0 else 0
    return {
        "total": total_budget,
        "used": used_amount,
        "remaining": remaining,
        "percentage": percentage,
        "department": budget.department,
        "fiscal_year": budget.fiscal_year,
        "fiscal_period": budget.fiscal_period
    }

def get_all_events(db):
    return db.query(BusinessEvent).order_by(BusinessEvent.created_at.desc()).all()

def get_all_vouchers(db):
    return db.query(FinancialVoucher).order_by(FinancialVoucher.voucher_date.desc()).all()

def get_recent_vouchers(db, limit=10):
    return db.query(FinancialVoucher).order_by(FinancialVoucher.voucher_date.desc()).limit(limit).all()

st.set_page_config(page_title="业财联动系统", layout="wide")

st.title("💰 制造业业财联动实时预算控制装置")
st.subheader("实时监控预算执行 · 自动化生成财务凭证 · 智能拦截超预算业务")

with st.sidebar:
    st.markdown("**💰 业财联动系统**")
    page = st.radio("导航", ["📊 预算看板", "📝 业务录入", "🧾 凭证查询", "⚙️ 凭证配置", "🚨 拦截测试", "📈 数据分析"])

def render_budget_overview():
    st.header("📊 预算概览")
    budget_data = get_budget_data(db)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("💰 预算总额", f"¥{budget_data['total']:,.2f}")
    with col2:
        used_color = "red" if budget_data['percentage'] > 90 else "orange" if budget_data['percentage'] > 70 else "green"
        st.metric("📉 已用金额", f"¥{budget_data['used']:,.2f}", f"{budget_data['percentage']:.1f}%")
    with col3:
        st.metric("✅ 剩余预算", f"¥{budget_data['remaining']:,.2f}", f"{100 - budget_data['percentage']:.1f}%")
    with col4:
        event_count = db.query(func.count(BusinessEvent.id)).scalar() or 0
        voucher_count = db.query(func.count(FinancialVoucher.id)).scalar() or 0
        st.metric("📋 业务统计", f"{event_count}/{voucher_count}", "事件/凭证")

    st.subheader("📊 预算使用进度")
    pct = budget_data['percentage']
    status_text = "🟢 预算充足" if pct <= 70 else "🟡 预算预警" if pct <= 90 else "🔴 预算紧张"
    st.progress(min(pct, 100) / 100, text=f"{pct:.1f}%")
    st.markdown(f"**{status_text}** - 已使用 ¥{budget_data['used']:,.2f}，剩余 ¥{budget_data['remaining']:,.2f}")

    col_a, col_b = st.columns([3, 2])
    
    with col_a:
        st.subheader("🧾 最近财务凭证")
        recent_vouchers = get_recent_vouchers(db, 5)
        if recent_vouchers:
            data = []
            for v in recent_vouchers:
                data.append({
                    "时间": v.voucher_date.strftime('%Y-%m-%d %H:%M'),
                    "凭证号": v.voucher_no,
                    "科目": f"{v.account_name}({v.account_code})",
                    "借方": f"¥{v.debit_amount:,.2f}" if v.debit_amount > 0 else "-",
                    "贷方": f"¥{v.credit_amount:,.2f}" if v.credit_amount > 0 else "-"
                })
            df = pd.DataFrame(data)
            df.index = range(1, len(df) + 1)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("暂无财务凭证数据")

    with col_b:
        st.subheader("📋 最近业务事件")
        recent_events = db.query(BusinessEvent).order_by(BusinessEvent.created_at.desc()).limit(7).all()
        if recent_events:
            for e in recent_events:
                color = "green" if e.total_amount <= budget_data['remaining'] else "red"
                with st.container():
                    st.markdown(f"**{e.material_name}**")
                    st.markdown(f"<span style='color:{color}'>¥{e.total_amount:,.2f}</span> | {e.document_no} | {e.department}", unsafe_allow_html=True)
        else:
            st.info("暂无业务事件")

def render_business_entry():
    st.header("📝 业务事件录入")
    budget_data = get_budget_data(db)
    
    st.info(f"当前预算状态: {budget_data['department']} | {budget_data['fiscal_year']}年{budget_data['fiscal_period']}期 | 剩余预算 ¥{budget_data['remaining']:,.2f}")

    with st.form("business_form"):
        row1 = st.columns(3)
        with row1[0]:
            event_type = st.selectbox("事件类型", ["领料单", "采购单", "销售单", "费用报销"])
        with row1[1]:
            document_no = st.text_input("单据编号", value="LLD-" + datetime.now().strftime('%Y%m%d%H%M%S'))
        with row1[2]:
            department = st.text_input("部门", value="生产部")

        row2 = st.columns(4)
        with row2[0]:
            material_code = st.text_input("物料编码", value="MAT001")
        with row2[1]:
            material_name = st.text_input("物料名称", placeholder="请输入物料名称")
        with row2[2]:
            quantity = st.number_input("数量", min_value=0.01, value=1.0, step=1.0)
        with row2[3]:
            unit_price = st.number_input("单价", min_value=0.01, value=100.0, step=10.0)

        total_amount = quantity * unit_price

        row3 = st.columns(2)
        with row3[0]:
            event_date = st.date_input("业务日期", value=datetime.now())
        with row3[1]:
            remarks = st.text_input("备注", placeholder="选填")

        st.markdown(f"**本次申请金额: ¥{total_amount:,.2f}**")
        
        submitted = st.form_submit_button("✅ 提交业务事件")

        if submitted:
            if not material_name:
                st.error("请填写物料名称！")
            elif total_amount > budget_data['remaining']:
                st.error(f"🚨 预算不足！申请金额 ¥{total_amount:,.2f} 超过剩余预算 ¥{budget_data['remaining']:,.2f}")
            else:
                existing = crud.get_business_event_by_document_no(db, document_no)
                if existing:
                    st.error(f"单据编号 {document_no} 已存在！")
                else:
                    try:
                        event_data = schemas.BusinessEventCreate(
                            event_type=event_type,
                            document_no=document_no,
                            department=department,
                            material_code=material_code,
                            material_name=material_name,
                            quantity=quantity,
                            unit_price=unit_price,
                            total_amount=total_amount,
                            event_date=datetime.combine(event_date, datetime.now().time()),
                            remarks=remarks or None
                        )
                        db_event = crud.create_business_event(db=db, event=event_data)
                        
                        st.success(f"✅ 业务事件创建成功！事件ID: {db_event.id} | 单据号: {db_event.document_no}")
                        
                        vouchers = crud.get_vouchers_by_event_id(db, db_event.id)
                        if vouchers:
                            with st.expander("查看生成的凭证"):
                                for v in vouchers:
                                    side = "借方" if v.debit_amount > 0 else "贷方"
                                    amount = v.debit_amount if v.debit_amount > 0 else v.credit_amount
                                    st.write(f"  {side}: {v.account_name}({v.account_code}) — ¥{amount:,.2f}")
                    except ValueError as e:
                        st.error(f"🚨 {e}")
                    except Exception as e:
                        st.error(f"创建失败: {e}")

def render_voucher_query():
    st.header("🧾 凭证查询")
    
    vouchers = get_all_vouchers(db)
    if vouchers:
        data = []
        for v in vouchers:
            data.append({
                "凭证号": v.voucher_no,
                "时间": v.voucher_date.strftime('%Y-%m-%d %H:%M:%S'),
                "科目代码": v.account_code,
                "科目名称": v.account_name,
                "借方金额": v.debit_amount,
                "贷方金额": v.credit_amount,
                "摘要": v.summary or "-"
            })
        df = pd.DataFrame(data)
        df.index = range(1, len(df) + 1)
        st.dataframe(df, use_container_width=True)
        
        total_debit = df["借方金额"].sum()
        total_credit = df["贷方金额"].sum()
        st.markdown(f"**借方合计: ¥{total_debit:,.2f} | 贷方合计: ¥{total_credit:,.2f}**")
        if total_debit == total_credit:
            st.success("✅ 借贷平衡")
        else:
            st.error("❌ 借贷不平衡")
    else:
        st.info("暂无凭证数据")

def render_voucher_config():
    st.header("⚙️ 凭证映射配置")
    st.info("修改科目代码后，科目名称将自动匹配；也可手动修改科目名称。修改后无需重启服务。")

    current_config = crud.load_voucher_config()

    st.subheader("当前生效配置")
    st.markdown(f"**🟦 借方科目**: {current_config['debit']['account_code']} - {current_config['debit']['account_name']}")
    st.markdown(f"**🟩 贷方科目**: {current_config['credit']['account_code']} - {current_config['credit']['account_name']}")

    if "debit_code_key" not in st.session_state:
        st.session_state.debit_code_key = current_config['debit']['account_code']
    if "debit_name_key" not in st.session_state:
        st.session_state.debit_name_key = current_config['debit']['account_name']
    if "credit_code_key" not in st.session_state:
        st.session_state.credit_code_key = current_config['credit']['account_code']
    if "credit_name_key" not in st.session_state:
        st.session_state.credit_name_key = current_config['credit']['account_name']

    def on_debit_code_change():
        code = st.session_state.debit_code_key
        if code in ACCOUNT_MAPPING:
            st.session_state.debit_name_key = ACCOUNT_MAPPING[code]

    def on_credit_code_change():
        code = st.session_state.credit_code_key
        if code in ACCOUNT_MAPPING:
            st.session_state.credit_name_key = ACCOUNT_MAPPING[code]

    def on_debit_name_change():
        name = st.session_state.debit_name_key
        if name in NAME_TO_CODE_MAPPING:
            st.session_state.debit_code_key = NAME_TO_CODE_MAPPING[name]

    def on_credit_name_change():
        name = st.session_state.credit_name_key
        if name in NAME_TO_CODE_MAPPING:
            st.session_state.credit_code_key = NAME_TO_CODE_MAPPING[name]

    st.subheader("修改配置")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**🟦 借方科目**")
        debit_code = st.text_input("科目代码", key="debit_code_key", on_change=on_debit_code_change)
        debit_name = st.text_input("科目名称", key="debit_name_key", on_change=on_debit_name_change)
        if debit_code in ACCOUNT_MAPPING:
            st.caption(f"💡 系统识别: {ACCOUNT_MAPPING[debit_code]}")
    with col2:
        st.markdown("**🟩 贷方科目**")
        credit_code = st.text_input("科目代码", key="credit_code_key", on_change=on_credit_code_change)
        credit_name = st.text_input("科目名称", key="credit_name_key", on_change=on_credit_name_change)
        if credit_code in ACCOUNT_MAPPING:
            st.caption(f"💡 系统识别: {ACCOUNT_MAPPING[credit_code]}")

    col_save, col_reset = st.columns(2)
    with col_save:
        if st.button("💾 保存配置", use_container_width=True):
            new_config = {
                "debit": {"account_code": debit_code, "account_name": debit_name},
                "credit": {"account_code": credit_code, "account_name": credit_name}
            }
            success, msg = crud.save_voucher_config(new_config)
            if success:
                st.success(f"✅ 配置保存成功！将使用 {debit_name}({debit_code}) / {credit_name}({credit_code})")
            else:
                st.error(f"❌ {msg}")
    with col_reset:
        if st.button("🔄 重置为当前配置", use_container_width=True):
            st.session_state.debit_code_key = current_config['debit']['account_code']
            st.session_state.debit_name_key = current_config['debit']['account_name']
            st.session_state.credit_code_key = current_config['credit']['account_code']
            st.session_state.credit_name_key = current_config['credit']['account_name']
            st.rerun()

    st.subheader("📋 常用科目模板")
    templates = {
        "生产领料": {"debit": {"account_code": "5401", "account_name": "生产成本"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "制造费用": {"debit": {"account_code": "5101", "account_name": "制造费用"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "管理费用": {"debit": {"account_code": "6602", "account_name": "管理费用"}, "credit": {"account_code": "2211", "account_name": "应付职工薪酬"}},
        "销售费用": {"debit": {"account_code": "6601", "account_name": "销售费用"}, "credit": {"account_code": "1002", "account_name": "银行存款"}},
    }
    cols = st.columns(2)
    for i, (name, tmpl) in enumerate(templates.items()):
        with cols[i % 2]:
            if st.button(f"{name}: {tmpl['debit']['account_name']} → {tmpl['credit']['account_name']}", key=f"tmpl_{i}"):
                st.session_state.debit_code_key = tmpl['debit']['account_code']
                st.session_state.debit_name_key = tmpl['debit']['account_name']
                st.session_state.credit_code_key = tmpl['credit']['account_code']
                st.session_state.credit_name_key = tmpl['credit']['account_name']
                success, msg = crud.save_voucher_config(tmpl)
                if success:
                    st.success(f"已切换为「{name}」模板")
                    st.rerun()
                else:
                    st.error(f"❌ {msg}")

    with st.expander("📖 科目代码参考表"):
        mapping_data = [{"科目代码": k, "科目名称": v} for k, v in sorted(ACCOUNT_MAPPING.items())]
        st.dataframe(pd.DataFrame(mapping_data), use_container_width=True, hide_index=True)

def render_intercept_test():
    st.header("🚨 预算拦截测试")
    budget_data = get_budget_data(db)
    
    st.info(f"当前预算: ¥{budget_data['total']:,.2f} | 已使用: ¥{budget_data['used']:,.2f} | 剩余: ¥{budget_data['remaining']:,.2f}")
    
    test_amount = st.number_input("输入测试金额", min_value=0.01, value=budget_data['remaining'] + 10000, step=1000.0)
    
    if st.button("🚨 提交超额测试"):
        test_doc_no = "TEST-OVER-" + datetime.now().strftime('%Y%m%d%H%M%S')
        try:
            event_data = schemas.BusinessEventCreate(
                event_type="领料单",
                document_no=test_doc_no,
                department="测试部",
                material_code="TEST-OVER",
                material_name="超预算测试材料",
                quantity=1.0,
                unit_price=test_amount,
                total_amount=test_amount,
                event_date=datetime.now(),
                remarks="拦截测试"
            )
            db_event = crud.create_business_event(db=db, event=event_data)
            st.warning(f"⚠️ 超额请求未被拦截！工单已生成 (ID: {db_event.id})，预算控制可能存在问题")
        except ValueError as e:
            st.error(f"🚨 拦截成功！{e}")
            db.rollback()
            events = crud.get_business_event_by_document_no(db, test_doc_no)
            if not events:
                st.success("✅ 验证通过：数据库中不存在该超预算事件，拦截生效")

def render_data_analysis():
    st.header("📈 数据分析")
    
    all_events = get_all_events(db)
    all_vouchers = get_all_vouchers(db)
    
    st.subheader("📊 统计概览")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("业务事件数", len(all_events))
    with col2:
        st.metric("财务凭证数", len(all_vouchers))
    with col3:
        total = sum(e.total_amount for e in all_events) if all_events else 0
        st.metric("业务总额", f"¥{total:,.2f}")
    with col4:
        avg = total / len(all_events) if all_events else 0
        st.metric("平均金额", f"¥{avg:,.2f}")

    if all_events:
        df_events = pd.DataFrame([{"物料": e.material_name, "金额": e.total_amount, "部门": e.department} for e in all_events])
        st.subheader("📦 业务事件按物料统计")
        st.dataframe(df_events.groupby("物料").agg({"金额": ["count", "sum", "mean"]}), use_container_width=True)

    if all_vouchers:
        df_vouchers = pd.DataFrame([{"科目代码": v.account_code, "科目名称": v.account_name, "借方": v.debit_amount, "贷方": v.credit_amount} for v in all_vouchers])
        st.subheader("🧾 凭证按科目统计")
        st.dataframe(df_vouchers.groupby(["科目代码", "科目名称"]).sum(), use_container_width=True)

if page == "📊 预算看板":
    render_budget_overview()
elif page == "📝 业务录入":
    render_business_entry()
elif page == "🧾 凭证查询":
    render_voucher_query()
elif page == "⚙️ 凭证配置":
    render_voucher_config()
elif page == "🚨 拦截测试":
    render_intercept_test()
elif page == "📈 数据分析":
    render_data_analysis()
