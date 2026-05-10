import streamlit as st

st.set_page_config(page_title="业财联动预算控制", page_icon="💰", layout="wide", initial_sidebar_state="expanded")

from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from models import Base, Budget, BusinessEvent, FinancialVoucher
from datetime import datetime, timedelta
import json
import os
import urllib.request
import pandas as pd
from io import BytesIO

DATABASE_URL = "sqlite:///./budget_control.db"
API_BASE = "http://localhost:8000"
VOUCHER_CONFIG_FILE = "voucher_config.json"

@st.cache_resource
def init_database():
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    return engine

engine = init_database()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        return db
    except:
        db.close()

def get_budget_data(db):
    budget = db.query(Budget).order_by(Budget.created_at.desc()).first()
    if not budget:
        return {"total": 0, "used": 0, "remaining": 0, "percentage": 0, "department": "-", "fiscal_year": "-", "fiscal_period": "-"}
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

def load_voucher_config():
    if os.path.exists(VOUCHER_CONFIG_FILE):
        with open(VOUCHER_CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {"debit": {"account_code": "5401", "account_name": "生产成本"}, "credit": {"account_code": "1403", "account_name": "原材料"}}

def save_voucher_config(config):
    with open(VOUCHER_CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def api_post(path, data):
    req = urllib.request.Request(f"{API_BASE}{path}", data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        r = urllib.request.urlopen(req)
        return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())

def export_to_excel(data):
    df = pd.DataFrame(data)
    output = BytesIO()
    writer = pd.ExcelWriter(output, engine='openpyxl')
    df.to_excel(writer, index=False, sheet_name='数据')
    writer.close()
    output.seek(0)
    return output

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    :root {
        --blue: #0071e3;
        --blue-light: #e8f0fe;
        --gray-900: #1d1d1f;
        --gray-700: #424245;
        --gray-500: #6e6e73;
        --gray-400: #86868b;
        --gray-200: #e5e5ea;
        --gray-100: #f2f2f7;
        --green: #34c759;
        --green-bg: #e8f9ee;
        --red: #ff3b30;
        --red-bg: #ffe5e3;
        --orange: #ff9500;
        --orange-bg: #fff3e0;
    }

    html, body, [data-testid="stApp"] {
        background: #f5f5f7 !important;
        font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', 'PingFang SC', 'Microsoft YaHei', sans-serif !important;
    }

    .card {
        background: #ffffff !important;
        border-radius: 20px !important;
        border: 1px solid rgba(0, 0, 0, 0.06) !important;
        box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06) !important;
        padding: 24px !important;
        margin-bottom: 20px !important;
    }

    .card-title {
        font-size: 16px; font-weight: 600; color: var(--gray-900);
        margin-bottom: 16px; letter-spacing: -0.01em;
    }

    .metric-label {
        font-size: 13px; font-weight: 500; color: var(--gray-400);
        letter-spacing: 0.02em; margin-bottom: 6px;
    }

    .metric-value {
        font-size: 28px; font-weight: 700; color: var(--gray-900);
        letter-spacing: -0.02em; line-height: 1.2;
    }

    .metric-sub {
        font-size: 13px; color: var(--gray-400); margin-top: 6px;
    }

    .badge-green {
        background: var(--green-bg); color: #1b7a3d; padding: 6px 14px;
        border-radius: 20px; font-size: 13px; font-weight: 600;
        display: inline-block;
    }

    .badge-red {
        background: var(--red-bg); color: #c42b1c; padding: 6px 14px;
        border-radius: 20px; font-size: 13px; font-weight: 600;
        display: inline-block;
    }

    .badge-orange {
        background: var(--orange-bg); color: #b36a00; padding: 6px 14px;
        border-radius: 20px; font-size: 13px; font-weight: 600;
        display: inline-block;
    }

    .badge-blue {
        background: var(--blue-light); color: var(--blue); padding: 6px 14px;
        border-radius: 20px; font-size: 13px; font-weight: 600;
        display: inline-block;
    }

    .result-box-success {
        background: var(--green-bg); border: 1px solid #b9e4c8;
        border-radius: 16px; padding: 24px; text-align: center;
    }

    .result-box-error {
        background: var(--red-bg); border: 1px solid #f5b8b3;
        border-radius: 16px; padding: 24px; text-align: center;
    }

    .data-table { width: 100%; border-collapse: collapse; }
    .data-table th {
        text-align: left !important; padding: 12px 16px !important; font-size: 12px; font-weight: 600;
        color: var(--gray-400) !important; text-transform: uppercase; letter-spacing: 0.06em;
        border-bottom: 2px solid var(--gray-200);
    }
    .data-table td {
        text-align: left !important; padding: 12px 16px !important; font-size: 14px;
        color: #1d1d1f !important; border-bottom: 1px solid var(--gray-100);
    }
    .data-table tr:hover td { background: var(--gray-100); }

    .progress-bar-bg {
        height: 12px; background: var(--gray-100); border-radius: 6px; overflow: hidden;
    }
    .progress-bar-fill {
        height: 100%; border-radius: 6px; transition: width 0.6s ease;
    }
    .progress-safe { background: linear-gradient(90deg, #34c759, #30d158); }
    .progress-warning { background: linear-gradient(90deg, #ffcc00, #ffd60a); }
    .progress-danger { background: linear-gradient(90deg, #ff3b30, #ff453a); }

    .section-header {
        font-size: 22px; font-weight: 700; color: var(--gray-900);
        letter-spacing: -0.02em; margin-bottom: 8px;
    }

    .section-desc {
        font-size: 14px; color: var(--gray-400); margin-bottom: 24px;
    }

    .event-item {
        padding: 14px 0; border-bottom: 1px solid var(--gray-100);
    }
    .event-item:last-child { border-bottom: none; }

    .stat-grid {
        display: grid; grid-template-columns: repeat(3, 1fr);
        gap: 20px; text-align: center;
    }

    div[data-testid="stSidebar"] {
        background: #ffffff !important;
        border-right: 1px solid var(--gray-200) !important;
    }

    div[data-testid="stSidebar"] [data-testid="stSidebarNav"] { display: none; }

    .sidebar-title {
        font-size: 18px; font-weight: 700; color: var(--gray-900);
        padding: 20px 24px 16px; border-bottom: 1px solid var(--gray-100);
    }

    .fade-in {
        animation: fadeIn 0.4s ease forwards;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="sidebar-title" style="color: white;">💰 业财联动系统</div>', unsafe_allow_html=True)
    page = st.radio(
        "导航",
        ["📊 预算看板", "📝 业务录入", "🧾 凭证查询", "⚙️ 凭证配置", "🚨 拦截测试", "📈 数据分析"],
        label_visibility="hidden"
    )

db = get_db()

st.markdown("""
<div style="padding: 24px 0 8px;">
    <div class="section-header">💰 制造业业财联动实时预算控制装置</div>
    <div style="font-size: 14px; color: #86868b;">实时监控预算执行 · 自动化生成财务凭证 · 智能拦截超预算业务</div>
</div>
<hr style="border: none; border-top: 1px solid #e5e5ea; margin: 12px 0 24px;">
""", unsafe_allow_html=True)


def render_budget_overview():
    budget_data = get_budget_data(db)

    col_title, col_btns = st.columns([3, 1])
    with col_title:
        st.markdown('<div class="section-header">预算概览</div>', unsafe_allow_html=True)
    with col_btns:
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔄 刷新", use_container_width=True):
                st.rerun()
        with c2:
            if st.button("📤 导出", use_container_width=True):
                st.success("报表导出功能已就绪")

    stats = st.columns(4)

    with stats[0]:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">💰 预算总额</div>
            <div class="metric-value">¥{budget_data['total']:,.2f}</div>
            <div class="metric-sub">{budget_data['department']} | {budget_data['fiscal_year']}年{budget_data['fiscal_period']}期</div>
        </div>
        """, unsafe_allow_html=True)

    with stats[1]:
        pct = budget_data['percentage']
        used_color = '#ff3b30' if pct > 90 else '#ff9500' if pct > 70 else '#1d1d1f'
        used_html = """
        <div class="card fade-in">
            <div class="metric-label">📉 已用金额</div>
            <div class="metric-value" style="color: {used_color};">¥{used:,.2f}</div>
            <div class="metric-sub">使用率 {pct_val:.1f}%</div>
        </div>
        """.format(used_color=used_color, used=budget_data['used'], pct_val=pct)
        st.markdown(used_html, unsafe_allow_html=True)

    with stats[2]:
        remaining_pct = 100 - pct
        remaining_html = """
        <div class="card fade-in">
            <div class="metric-label">✅ 剩余预算</div>
            <div class="metric-value" style="color: #34c759;">¥{remaining:,.2f}</div>
            <div class="metric-sub">剩余 {remaining_pct:.1f}%</div>
        </div>
        """.format(remaining=budget_data['remaining'], remaining_pct=remaining_pct)
        st.markdown(remaining_html, unsafe_allow_html=True)

    with stats[3]:
        event_count = db.query(func.count(BusinessEvent.id)).scalar() or 0
        voucher_count = db.query(func.count(FinancialVoucher.id)).scalar() or 0
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">📋 业务统计</div>
            <div class="metric-value">{event_count} / {voucher_count}</div>
            <div class="metric-sub">事件数 / 凭证数</div>
        </div>
        """, unsafe_allow_html=True)

    pct = budget_data['percentage']
    if pct > 90:
        progress_color = '#ff3b30'
        badge_bg = '#ffe5e3'
        badge_text_color = '#c42b1c'
        badge_text = '🔴 预算紧张'
    elif pct > 70:
        progress_color = '#ffcc00'
        badge_bg = '#fff3e0'
        badge_text_color = '#996300'
        badge_text = '🟡 预算预警'
    else:
        progress_color = '#34c759'
        badge_bg = '#e8f9ee'
        badge_text_color = '#1b7a3d'
        badge_text = '🟢 预算充足'

    progress_width = min(pct, 100)
    progress_html = f"""
    <div style="background: #ffffff; border-radius: 20px; border: 1px solid rgba(0, 0, 0, 0.06); box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06); padding: 24px; margin-bottom: 20px;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <div>
                <div style="font-size: 16px; font-weight: 600; color: #1d1d1f; margin-bottom: 4px;">📊 预算使用进度</div>
                <div style="font-size: 13px; color: #86868b;">实时监控预算消耗情况</div>
            </div>
            <div style="background: {badge_bg}; color: {badge_text_color}; padding: 6px 14px; border-radius: 20px; font-size: 13px; font-weight: 600; display: inline-block;">{badge_text}</div>
        </div>
        <div style="height: 12px; background: #f2f2f7; border-radius: 6px; overflow: hidden;">
            <div style="height: 100%; border-radius: 6px; transition: width 0.6s ease; background: linear-gradient(90deg, {progress_color}, {progress_color}); width: {progress_width:.1f}%;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; margin-top: 10px; font-size: 13px; color: #86868b;">
            <span>¥{budget_data['used']:,.2f} 已使用</span>
            <span>¥{budget_data['remaining']:,.2f} 剩余</span>
        </div>
    </div>
    """
    st.markdown(progress_html, unsafe_allow_html=True)

    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.markdown('<div class="card fade-in"><div class="card-title">🧾 最近财务凭证</div>', unsafe_allow_html=True)
        recent_vouchers = get_recent_vouchers(db, 10)
        if recent_vouchers:
            st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>时间</th><th>凭证号</th><th>科目</th><th>借方</th><th>贷方</th></tr></thead><tbody>', unsafe_allow_html=True)
            for v in recent_vouchers:
                debit_str = f'¥{v.debit_amount:,.2f}' if v.debit_amount > 0 else '-'
                credit_str = f'¥{v.credit_amount:,.2f}' if v.credit_amount > 0 else '-'
                date_str = v.voucher_date.strftime('%Y-%m-%d %H:%M')
                row_html = '<tr><td>{date}</td><td>{voucher_no}</td><td>{account_name}({account_code})</td><td>{debit}</td><td>{credit}</td></tr>'.format(
                    date=date_str, voucher_no=v.voucher_no, account_name=v.account_name, 
                    account_code=v.account_code, debit=debit_str, credit=credit_str)
                st.markdown(row_html, unsafe_allow_html=True)
            st.markdown('</tbody></table></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无财务凭证数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="card fade-in"><div class="card-title">📋 最近业务事件</div>', unsafe_allow_html=True)
        recent_events = db.query(BusinessEvent).order_by(BusinessEvent.created_at.desc()).limit(7).all()
        if recent_events:
            for e in recent_events:
                amt_color = '#34c759' if e.total_amount <= budget_data['remaining'] else '#ff3b30'
                date_str = e.event_date.strftime('%m-%d %H:%M')
                event_html = """
                <div class="event-item">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px;">
                        <span style="font-weight: 600; color: #1d1d1f;">{material_name}</span>
                        <span style="font-size: 14px; font-weight: 600; color: {amt_color};">¥{amount:,.2f}</span>
                    </div>
                    <div style="font-size: 12px; color: #86868b;">{doc_no} · {dept} · {date}</div>
                </div>
                """.format(material_name=e.material_name, amt_color=amt_color, amount=e.total_amount,
                           doc_no=e.document_no, dept=e.department, date=date_str)
                st.markdown(event_html, unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无业务事件</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


def render_business_entry():
    budget_data = get_budget_data(db)

    st.markdown('<div class="section-header">业务事件录入</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">录入领料单等业务事件，系统自动进行预算检查和凭证生成</div>', unsafe_allow_html=True)

    pct = budget_data['percentage']
    bar_class = 'progress-danger' if pct > 90 else 'progress-warning' if pct > 70 else 'progress-safe'
    progress_width = min(pct, 100)
    remaining_pct = 100 - pct
    budget_status_html = """
    <div class="card fade-in" style="margin-bottom: 24px;">
        <div style="background: #e8f0fe; border-radius: 16px; padding: 20px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-size: 14px; font-weight: 600; color: #0071e3; margin-bottom: 4px;">💡 当前预算状态</div>
                    <div style="font-size: 13px; color: #6e6e73;">{department} | {year}年{period}期</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 24px; font-weight: 700; color: #1d1d1f;">¥{remaining:,.2f}</div>
                    <div style="font-size: 13px; color: #86868b;">剩余预算</div>
                </div>
            </div>
            <div style="margin-top: 16px;">
                <div class="progress-bar-bg" style="height: 8px;">
                    <div class="progress-bar-fill {bar_class}" style="width: {progress_width:.1f}%;"></div>
                </div>
            </div>
            <div style="display: flex; justify-content: space-between; margin-top: 8px; font-size: 12px; color: #6e6e73;">
                <span>已使用: ¥{used:,.2f} ({pct:.1f}%)</span>
                <span>剩余: ¥{remaining:,.2f} ({remaining_pct:.1f}%)</span>
            </div>
        </div>
    </div>
    """.format(department=budget_data['department'], year=budget_data['fiscal_year'], period=budget_data['fiscal_period'],
               remaining=budget_data['remaining'], bar_class=bar_class, progress_width=progress_width,
               used=budget_data['used'], pct=pct, remaining_pct=remaining_pct)
    st.markdown(budget_status_html, unsafe_allow_html=True)

    with st.form("business_form"):
        st.markdown('<div class="card"><div class="card-title">📝 业务信息</div>', unsafe_allow_html=True)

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

        is_within_budget = total_amount <= budget_data['remaining']
        chip_class = 'badge-green' if is_within_budget else 'badge-red'
        chip_text = '✓ 预算充足' if is_within_budget else '✗ 预算不足'
        amt_color = '#0071e3' if is_within_budget else '#ff3b30'

        st.markdown(f"""
        <div style="background: #f2f2f7; border-radius: 16px; padding: 20px; margin-top: 16px;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <div style="font-size: 13px; color: #86868b; margin-bottom: 4px;">本次申请金额</div>
                    <div style="font-size: 32px; font-weight: 700; color: {amt_color};">¥{total_amount:,.2f}</div>
                </div>
                <div style="text-align: right;">
                    <div style="font-size: 13px; color: #86868b; margin-bottom: 4px;">预算余额</div>
                    <div style="font-size: 20px; font-weight: 600; color: #34c759;">¥{budget_data['remaining']:,.2f}</div>
                </div>
            </div>
            <div style="margin-top: 12px;">
                <span class="{chip_class}">{chip_text}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        submitted = st.form_submit_button("✅ 提交业务事件", use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

        if submitted:
            if not material_name:
                st.error("请填写物料名称！")
            elif total_amount > budget_data['remaining']:
                st.markdown(f"""
                <div class="result-box-error fade-in">
                    <div style="font-size: 22px; font-weight: 700; color: #c42b1c; margin-bottom: 10px;">🚨 预算拦截</div>
                    <div style="font-size: 15px; color: #6e2020;">申请金额 ¥{total_amount:,.2f} 超过剩余预算 ¥{budget_data['remaining']:,.2f}</div>
                    <div style="font-size: 15px; color: #6e2020; margin-top: 6px;">业务事件已被阻断，工单未生成</div>
                    <div style="font-size: 13px; color: #86868b; margin-top: 12px;">如需继续，请调整申请金额或联系财务部门调整预算</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                code, data = api_post("/business-events/", {
                    "event_type": event_type,
                    "document_no": document_no,
                    "department": department,
                    "material_code": material_code,
                    "material_name": material_name,
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "total_amount": total_amount,
                    "event_date": str(event_date) + "T10:00:00",
                    "remarks": remarks
                })
                if code == 200:
                    st.markdown(f"""
                    <div class="result-box-success fade-in">
                        <div style="font-size: 22px; font-weight: 700; color: #1b7a3d; margin-bottom: 10px;">✅ 创建成功</div>
                        <div style="font-size: 15px; color: #2d6a3e;">事件ID: {data.get('id')} | 单据号: {data.get('document_no')}</div>
                        <div style="font-size: 15px; color: #2d6a3e; margin-top: 6px;">已自动生成财务凭证（复式记账）</div>
                    </div>
                    """, unsafe_allow_html=True)
                    with st.expander("查看生成的凭证"):
                        vouchers = data.get("vouchers", [])
                        if vouchers:
                            for v in vouchers:
                                side = "借方" if v["debit_amount"] > 0 else "贷方"
                                amount = v["debit_amount"] if v["debit_amount"] > 0 else v["credit_amount"]
                                st.write(f"  {side}: {v['account_name']}({v['account_code']}) — ¥{amount:,.2f}")
                elif code == 400 and "预算不足" in data.get("detail", ""):
                    st.markdown(f"""
                    <div class="result-box-error fade-in">
                        <div style="font-size: 22px; font-weight: 700; color: #c42b1c; margin-bottom: 10px;">🚨 预算拦截</div>
                        <div style="font-size: 15px; color: #6e2020;">{data.get('detail', '')}</div>
                        <div style="font-size: 15px; color: #6e2020; margin-top: 6px;">业务事件已被阻断，工单未生成</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(f"创建失败: {data.get('detail', '未知错误')}")


def render_voucher_query():
    all_vouchers = get_all_vouchers(db)

    st.markdown('<div class="section-header">财务凭证查询</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">查询和筛选财务凭证，支持按科目、关键词和日期范围筛选</div>', unsafe_allow_html=True)

    st.markdown('<div class="card fade-in"><div class="card-title">🔍 筛选条件</div>', unsafe_allow_html=True)

    filter_row1 = st.columns(4)
    with filter_row1[0]:
        account_filter = st.text_input("科目代码", placeholder="如: 5401")
    with filter_row1[1]:
        keyword_filter = st.text_input("关键词搜索", placeholder="凭证号/科目名称")
    with filter_row1[2]:
        start_date = st.date_input("开始日期", value=datetime.now() - timedelta(days=30))
    with filter_row1[3]:
        end_date = st.date_input("结束日期", value=datetime.now())

    filter_row2 = st.columns(2)
    with filter_row2[0]:
        limit_filter = st.slider("显示条数", min_value=5, max_value=100, value=25)
    with filter_row2[1]:
        export_btn = st.button("📤 导出Excel", use_container_width=True)

    st.markdown('</div>', unsafe_allow_html=True)

    filtered = all_vouchers
    if account_filter:
        filtered = [v for v in filtered if account_filter in v.account_code]
    if keyword_filter:
        filtered = [v for v in filtered if keyword_filter in v.voucher_no or keyword_filter in v.account_name]
    filtered = [v for v in filtered if start_date <= v.voucher_date.date() <= end_date]
    filtered = filtered[:limit_filter]

    st.markdown(f"""
    <div class="card fade-in">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
            <div class="card-title" style="margin-bottom: 0;">🧾 凭证列表</div>
            <div style="font-size: 14px; color: #86868b;">共找到 <strong style="color: #1d1d1f;">{len(filtered)}</strong> 条记录</div>
        </div>
    """, unsafe_allow_html=True)

    if filtered:
        st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>凭证号</th><th>时间</th><th>科目代码</th><th>科目名称</th><th>借方金额</th><th>贷方金额</th><th>摘要</th></tr></thead><tbody>', unsafe_allow_html=True)
        for v in filtered:
            date_str = v.voucher_date.strftime('%Y-%m-%d %H:%M:%S')
            row_html = '<tr><td>{voucher_no}</td><td>{date}</td><td>{account_code}</td><td>{account_name}</td><td>¥{debit:,.2f}</td><td>¥{credit:,.2f}</td><td>{summary}</td></tr>'.format(
                voucher_no=v.voucher_no, date=date_str, account_code=v.account_code, 
                account_name=v.account_name, debit=v.debit_amount, credit=v.credit_amount, 
                summary=v.summary or '-')
            st.markdown(row_html, unsafe_allow_html=True)
        st.markdown('</tbody></table></div>', unsafe_allow_html=True)

        total_debit = sum(v.debit_amount for v in filtered)
        total_credit = sum(v.credit_amount for v in filtered)
        balanced = total_debit == total_credit
        balance_text = '✅ 平衡' if balanced else '❌ 不平衡'
        balance_color = '#34c759' if balanced else '#ff3b30'

        st.markdown(f"""
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; margin-top: 24px; padding-top: 20px; border-top: 1px solid #e5e5ea; text-align: center;">
            <div>
                <div style="font-size: 24px; font-weight: 700; color: #1d1d1f;">{len(filtered)}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">凭证总数</div>
            </div>
            <div>
                <div style="font-size: 24px; font-weight: 700; color: #1d1d1f;">¥{total_debit:,.2f}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">借方合计</div>
            </div>
            <div>
                <div style="font-size: 24px; font-weight: 700; color: #1d1d1f;">¥{total_credit:,.2f}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">贷方合计</div>
            </div>
            <div>
                <div style="font-size: 24px; font-weight: 700; color: {balance_color};">{balance_text}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">借贷校验</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if export_btn:
            data = []
            for v in filtered:
                data.append({
                    "凭证号": v.voucher_no,
                    "时间": v.voucher_date.strftime('%Y-%m-%d %H:%M:%S'),
                    "科目代码": v.account_code,
                    "科目名称": v.account_name,
                    "借方金额": v.debit_amount,
                    "贷方金额": v.credit_amount,
                    "摘要": v.summary or ''
                })
            excel_file = export_to_excel(data)
            st.download_button(
                label="📥 下载Excel文件",
                data=excel_file,
                file_name='vouchers.xlsx',
                mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                use_container_width=True
            )
    else:
        st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无符合条件的凭证数据</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def render_voucher_config():
    current_config = load_voucher_config()

    st.markdown('<div class="section-header">凭证映射配置</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">修改配置后无需重启服务，新业务事件将自动使用新科目映射</div>', unsafe_allow_html=True)

    col_d, col_c = st.columns(2)
    with col_d:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">🟦 借方科目</div>
            <div style="font-size: 40px; font-weight: 700; color: #1d1d1f;">{current_config['debit']['account_code']}</div>
            <div style="font-size: 16px; color: #6e6e73; margin-top: 4px;">{current_config['debit']['account_name']}</div>
        </div>
        """, unsafe_allow_html=True)
    with col_c:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">🟩 贷方科目</div>
            <div style="font-size: 40px; font-weight: 700; color: #1d1d1f;">{current_config['credit']['account_code']}</div>
            <div style="font-size: 16px; color: #6e6e73; margin-top: 4px;">{current_config['credit']['account_name']}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="card fade-in" style="margin-top: 24px;"><div class="card-title">⚙️ 修改配置</div>', unsafe_allow_html=True)

    with st.form("config_form"):
        row1 = st.columns(4)
        with row1[0]:
            new_debit_code = st.text_input("借方科目代码", value=current_config['debit']['account_code'])
        with row1[1]:
            new_debit_name = st.text_input("借方科目名称", value=current_config['debit']['account_name'])
        with row1[2]:
            new_credit_code = st.text_input("贷方科目代码", value=current_config['credit']['account_code'])
        with row1[3]:
            new_credit_name = st.text_input("贷方科目名称", value=current_config['credit']['account_name'])

        submitted = st.form_submit_button("💾 保存配置", use_container_width=True)

        if submitted:
            save_voucher_config({
                "debit": {"account_code": new_debit_code, "account_name": new_debit_name},
                "credit": {"account_code": new_credit_code, "account_name": new_credit_name}
            })
            st.markdown("""
            <div class="result-box-success fade-in">
                <div style="font-size: 20px; font-weight: 700; color: #1b7a3d; margin-bottom: 8px;">✅ 配置已保存</div>
                <div style="font-size: 14px; color: #2d6a3e;">新配置已写入 voucher_config.json，后续业务事件将使用新科目映射</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    templates = {
        "生产领料（默认）": {"debit": {"account_code": "5401", "account_name": "生产成本"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "制造费用": {"debit": {"account_code": "5101", "account_name": "制造费用"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "管理费用": {"debit": {"account_code": "6602", "account_name": "管理费用"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "销售费用": {"debit": {"account_code": "6601", "account_name": "销售费用"}, "credit": {"account_code": "1403", "account_name": "原材料"}},
        "固定资产": {"debit": {"account_code": "1601", "account_name": "固定资产"}, "credit": {"account_code": "1002", "account_name": "银行存款"}},
        "应付账款": {"debit": {"account_code": "2202", "account_name": "应付账款"}, "credit": {"account_code": "6001", "account_name": "主营业务收入"}},
    }

    st.markdown('<div class="card fade-in" style="margin-top: 24px;"><div class="card-title">📋 常用科目模板</div>', unsafe_allow_html=True)

    cols = st.columns(3)
    idx = 0
    for name, tmpl in templates.items():
        with cols[idx % 3]:
            btn_label = f"{name} | {tmpl['debit']['account_name']}({tmpl['debit']['account_code']}) → {tmpl['credit']['account_name']}({tmpl['credit']['account_code']})"
            if st.button(btn_label, use_container_width=True, key=f"tmpl_{idx}"):
                save_voucher_config(tmpl)
                st.success(f"已切换为「{name}」模板")
                st.rerun()
        idx += 1

    st.markdown('</div>', unsafe_allow_html=True)


def render_intercept_test():
    budget_data = get_budget_data(db)

    st.markdown('<div class="section-header">预算拦截测试</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">模拟超预算业务事件，验证拦截触发器是否正常工作</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="card fade-in">
        <div class="card-title">📊 当前预算状态</div>
        <div class="stat-grid">
            <div>
                <div style="font-size: 28px; font-weight: 700; color: #1d1d1f;">¥{budget_data['total']:,.2f}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">预算总额</div>
            </div>
            <div>
                <div style="font-size: 28px; font-weight: 700; color: #ff3b30;">¥{budget_data['used']:,.2f}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">已用金额</div>
            </div>
            <div>
                <div style="font-size: 28px; font-weight: 700; color: #34c759;">¥{budget_data['remaining']:,.2f}</div>
                <div style="font-size: 13px; color: #86868b; margin-top: 4px;">剩余预算</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="card fade-in"><div class="card-title">🎯 模拟超额录入</div>', unsafe_allow_html=True)

    test_amount = st.number_input("输入测试金额", min_value=0.01, value=budget_data['remaining'] + 10000, step=1000.0)
    over_amount = max(0, test_amount - budget_data['remaining'])

    st.markdown(f"""
    <div style="display: flex; justify-content: space-between; align-items: center; margin: 16px 0; padding: 16px; background: #f2f2f7; border-radius: 12px;">
        <div>
            <div style="font-size: 13px; color: #86868b;">测试金额</div>
            <div style="font-size: 24px; font-weight: 700; color: #ff3b30;">¥{test_amount:,.2f}</div>
        </div>
        <div>
            <div style="font-size: 13px; color: #86868b;">剩余预算</div>
            <div style="font-size: 24px; font-weight: 700; color: #34c759;">¥{budget_data['remaining']:,.2f}</div>
        </div>
        <div>
            <div style="font-size: 13px; color: #86868b;">预计超额</div>
            <div style="font-size: 24px; font-weight: 700; color: #ff9500;">¥{over_amount:,.2f}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🚨 提交超额测试", use_container_width=True):
        test_doc_no = "TEST-OVER-" + datetime.now().strftime('%Y%m%d%H%M%S')
        code, data = api_post("/business-events/", {
            "event_type": "领料单",
            "document_no": test_doc_no,
            "department": "测试部",
            "material_code": "TEST-OVER",
            "material_name": "超预算测试材料",
            "quantity": 1.0,
            "unit_price": test_amount,
            "total_amount": test_amount,
            "event_date": datetime.now().strftime('%Y-%m-%d') + "T10:00:00",
            "remarks": "拦截测试"
        })

        if code == 400 and "预算不足" in data.get("detail", ""):
            st.markdown(f"""
            <div class="result-box-error fade-in">
                <div style="font-size: 22px; font-weight: 700; color: #c42b1c; margin-bottom: 10px;">🚨 拦截成功</div>
                <div style="font-size: 15px; color: #6e2020;">申请金额: ¥{test_amount:,.2f}</div>
                <div style="font-size: 15px; color: #6e2020;">剩余预算: ¥{budget_data['remaining']:,.2f}</div>
                <div style="font-size: 15px; color: #6e2020;">超额: ¥{test_amount - budget_data['remaining']:,.2f}</div>
                <div style="font-size: 15px; color: #6e2020; margin-top: 8px;">✅ 工单未生成，业务事件已被阻断</div>
            </div>
        
            """, unsafe_allow_html=True)

            events = db.query(BusinessEvent).filter(BusinessEvent.document_no == test_doc_no).all()
            if len(events) == 0:
                st.success("✅ 验证通过：数据库中不存在该超预算事件，拦截生效")
        elif code == 200:
            st.error("⚠️ 超额请求未被拦截！预算控制可能存在问题")
        else:
            st.warning(f"请求返回: status={code}, detail={data}")

    st.markdown('</div>', unsafe_allow_html=True)


def render_data_analysis():
    all_events = get_all_events(db)
    all_vouchers = get_all_vouchers(db)

    st.markdown('<div class="section-header">数据分析</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-desc">多维度分析业务事件和财务凭证数据</div>', unsafe_allow_html=True)

    total_amount = sum(e.total_amount for e in all_events) if all_events else 0
    avg_amount = total_amount / len(all_events) if all_events else 0

    stats = st.columns(4)
    with stats[0]:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">📊 业务事件数</div>
            <div class="metric-value">{len(all_events)}</div>
            <div class="metric-sub">条记录</div>
        </div>
        """, unsafe_allow_html=True)
    with stats[1]:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">🧾 财务凭证数</div>
            <div class="metric-value">{len(all_vouchers)}</div>
            <div class="metric-sub">条记录</div>
        </div>
        """, unsafe_allow_html=True)
    with stats[2]:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">💰 业务总额</div>
            <div class="metric-value">¥{total_amount:,.2f}</div>
            <div class="metric-sub">累计金额</div>
        </div>
        """, unsafe_allow_html=True)
    with stats[3]:
        st.markdown(f"""
        <div class="card fade-in">
            <div class="metric-label">📈 平均金额</div>
            <div class="metric-value">¥{avg_amount:,.2f}</div>
            <div class="metric-sub">单笔均值</div>
        </div>
        """, unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📊 业务分析", "🧾 凭证分析", "📈 趋势分析"])

    with tab1:
        st.markdown('<div class="card"><div class="card-title">业务事件按物料统计</div>', unsafe_allow_html=True)
        if all_events:
            df_events = pd.DataFrame([{"material": e.material_name, "amount": e.total_amount, "department": e.department} for e in all_events])
            material_stats = df_events.groupby("material").agg(count=("amount", "count"), total=("amount", "sum"), avg=("amount", "mean")).reset_index()

            st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>物料名称</th><th>使用次数</th><th>总金额</th><th>平均金额</th></tr></thead><tbody>', unsafe_allow_html=True)
            for _, row in material_stats.iterrows():
                mat_row_html = '<tr><td>{material}</td><td>{count}</td><td>¥{total:,.2f}</td><td>¥{avg:,.2f}</td></tr>'.format(
                    material=row['material'], count=row['count'], total=row['total'], avg=row['avg'])
                st.markdown(mat_row_html, unsafe_allow_html=True)
            st.markdown('</tbody></table></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无业务事件数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card" style="margin-top: 20px;"><div class="card-title">业务事件按部门统计</div>', unsafe_allow_html=True)
        if all_events:
            dept_stats = df_events.groupby("department").agg(count=("amount", "count"), total=("amount", "sum")).reset_index()
            st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>部门</th><th>事件数</th><th>总金额</th><th>占比</th></tr></thead><tbody>', unsafe_allow_html=True)
            for _, row in dept_stats.iterrows():
                pct_val = (row['total'] / total_amount * 100) if total_amount > 0 else 0
                dept_row_html = '<tr><td>{dept}</td><td>{count}</td><td>¥{total:,.2f}</td><td>{pct:.1f}%</td></tr>'.format(
                    dept=row['department'], count=row['count'], total=row['total'], pct=pct_val)
                st.markdown(dept_row_html, unsafe_allow_html=True)
            st.markdown('</tbody></table></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无业务事件数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="card"><div class="card-title">凭证按科目统计</div>', unsafe_allow_html=True)
        if all_vouchers:
            df_vouchers = pd.DataFrame([{"account_code": v.account_code, "account_name": v.account_name, "debit": v.debit_amount, "credit": v.credit_amount} for v in all_vouchers])
            account_stats = df_vouchers.groupby(["account_code", "account_name"]).agg(debit_sum=("debit", "sum"), credit_sum=("credit", "sum"), count=("debit", "count")).reset_index()

            st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>科目代码</th><th>科目名称</th><th>借方合计</th><th>贷方合计</th><th>凭证数</th></tr></thead><tbody>', unsafe_allow_html=True)
            for _, row in account_stats.iterrows():
                acct_row_html = '<tr><td>{code}</td><td>{name}</td><td>¥{debit:,.2f}</td><td>¥{credit:,.2f}</td><td>{count}</td></tr>'.format(
                    code=row['account_code'], name=row['account_name'], debit=row['debit_sum'], credit=row['credit_sum'], count=row['count'])
                st.markdown(acct_row_html, unsafe_allow_html=True)
            st.markdown('</tbody></table></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无凭证数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card" style="margin-top: 20px;"><div class="card-title">借贷平衡校验</div>', unsafe_allow_html=True)
        if all_vouchers:
            total_debit = sum(v.debit_amount for v in all_vouchers)
            total_credit = sum(v.credit_amount for v in all_vouchers)
            balanced = total_debit == total_credit
            balance_text = '✅ 平衡' if balanced else '❌ 不平衡'
            balance_color = '#34c759' if balanced else '#ff3b30'

            st.markdown(f"""
            <div class="stat-grid">
                <div>
                    <div style="font-size: 28px; font-weight: 700; color: #1d1d1f;">¥{total_debit:,.2f}</div>
                    <div style="font-size: 13px; color: #86868b; margin-top: 4px;">借方合计</div>
                </div>
                <div>
                    <div style="font-size: 28px; font-weight: 700; color: #1d1d1f;">¥{total_credit:,.2f}</div>
                    <div style="font-size: 13px; color: #86868b; margin-top: 4px;">贷方合计</div>
                </div>
                <div>
                    <div style="font-size: 28px; font-weight: 700; color: {balance_color};">{balance_text}</div>
                    <div style="font-size: 13px; color: #86868b; margin-top: 4px;">校验结果</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无凭证数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="card"><div class="card-title">按日期统计</div>', unsafe_allow_html=True)
        if all_events:
            df_daily = pd.DataFrame([{"date": e.event_date.date(), "amount": e.total_amount} for e in all_events])
            daily_stats = df_daily.groupby("date").agg(count=("amount", "count"), total=("amount", "sum")).reset_index()

            st.markdown('<div style="overflow-x: auto;"><table class="data-table"><thead><tr><th>日期</th><th>事件数</th><th>总金额</th></tr></thead><tbody>', unsafe_allow_html=True)
            for _, row in daily_stats.iterrows():
                daily_row_html = '<tr><td>{date}</td><td>{count}</td><td>¥{total:,.2f}</td></tr>'.format(
                    date=row['date'], count=row['count'], total=row['total'])
                st.markdown(daily_row_html, unsafe_allow_html=True)
            st.markdown('</tbody></table></div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="text-align: center; padding: 30px; color: #86868b;">暂无业务事件数据</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)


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
