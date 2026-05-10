# 制造业业财联动实时预算控制装置

实时监控预算执行  自动化生成财务凭证  智能拦截超预算业务

## 项目简介

本系统是一套面向制造业的业财联动实时预算控制装置，实现了业务事件（领料、采购、销售等）与财务凭证的自动关联，并在业务发生时实时检查预算余额，对超预算业务进行自动拦截。

### 核心功能

| 功能 | 说明 |
|------|------|
| 预算看板 | 实时展示预算总额、已用金额、剩余预算及使用进度 |
| 业务录入 | 录入领料单、采购单、销售单、费用报销等业务事件 |
| 凭证查询 | 查询自动生成的财务凭证，校验借贷平衡 |
| 凭证配置 | 配置业务事件到会计科目的映射关系，支持常用模板一键切换 |
| 拦截测试 | 模拟超预算业务，验证预算拦截机制是否生效 |
| 数据分析 | 按物料、科目维度统计业务与凭证数据 |

## 技术架构

`
+-------------------------------------------+
|        Streamlit 前端 (端口 8501)          |
|        app.py - Web UI 交互界面            |
+-------------------+-----------------------+
                    | 直接调用 crud / models
+-------------------v-----------------------+
|        FastAPI 后端 (端口 8000)            |
|        main.py - REST API 服务            |
+-------------------+-----------------------+
                    | SQLAlchemy ORM
+-------------------v-----------------------+
|      SQLite 数据库 (budget_control.db)     |
|  business_events / financial_vouchers /    |
|  budgets                                   |
+-------------------------------------------+
`

- **后端框架**: FastAPI + Uvicorn
- **前端框架**: Streamlit
- **ORM**: SQLAlchemy
- **数据库**: SQLite
- **数据校验**: Pydantic

## 项目结构

`
 main.py              # FastAPI 后端入口，定义 REST API 路由
 app.py               # Streamlit 前端入口，定义 Web UI 页面
 database.py          # 数据库连接配置 (SQLite)
 models.py            # SQLAlchemy 数据模型定义
 schemas.py           # Pydantic 数据校验模型
 crud.py              # 数据库 CRUD 操作 & 预算检查 & 凭证生成逻辑
 init_db.py           # 数据库初始化脚本（含示例数据）
 start.py             # 后端启动脚本
 run_with_logs.py     # 前端启动脚本（带日志输出）
 requirements.txt     # Python 依赖
 voucher_config.json  # 凭证科目映射配置
 budget_control.db    # SQLite 数据库文件（运行后自动生成）
 .streamlit/
     config.toml      # Streamlit 配置
`

## 快速开始

### 环境要求

- Python 3.8+
- pip

### 1. 安装依赖

`ash
pip install -r requirements.txt
`

依赖清单：

| 包名 | 用途 |
|------|------|
| fastapi | 后端 Web 框架 |
| uvicorn | ASGI 服务器 |
| sqlalchemy | ORM 框架 |
| pydantic | 数据校验 |
| python-multipart | 文件上传支持 |
| streamlit | 前端 Web 框架 |

### 2. 初始化数据库

首次运行前，需初始化数据库并导入示例数据：

`ash
python init_db.py
`

该脚本会自动创建数据表并插入以下示例数据：

- 预算记录：生产部，2024年12期，总额 1,000,000.00 元
- 5 条业务事件（钢材、铝材、塑料原料、铜材、润滑油）
- 5 条财务凭证

### 3. 启动后端服务

`ash
python start.py
`

或使用 uvicorn 命令直接启动：

`ash
uvicorn main:app --host 0.0.0.0 --port 8000
`

后端启动后可访问：

- API 服务: http://localhost:8000
- Swagger 文档: http://localhost:8000/docs
- ReDoc 文档: http://localhost:8000/redoc

### 4. 启动前端服务

**新开一个终端窗口**，运行：

`ash
streamlit run app.py
`

或指定端口：

`ash
streamlit run app.py --server.port 8501
`

前端启动后自动打开浏览器访问: http://localhost:8501

### 5. 一键启动（可选）

如需同时运行前后端，可在两个终端分别执行上述命令，或使用以下方式：

**终端 1 - 后端：**
`ash
python start.py
`

**终端 2 - 前端：**
`ash
streamlit run app.py
`

## API 接口说明

### 业务事件

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /business-events/ | 创建业务事件（自动触发预算检查与凭证生成） |
| GET | /business-events/ | 获取业务事件列表 |
| GET | /business-events/{event_id} | 获取单个业务事件详情 |
| DELETE | /business-events/{event_id} | 删除业务事件 |

### 财务凭证

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /financial-vouchers/ | 获取财务凭证列表 |
| GET | /business-events/{event_id}/vouchers | 获取指定业务事件的凭证 |

### 预算管理

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /budgets/ | 创建预算 |
| GET | /budgets/ | 获取当前预算 |

### 凭证配置

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /voucher-config/ | 获取凭证科目映射配置 |
| PUT | /voucher-config/ | 更新凭证科目映射配置 |

## 数据模型

### BusinessEvent（业务事件）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| event_type | String | 事件类型（领料单/采购单/销售单/费用报销） |
| document_no | String | 单据编号（唯一） |
| department | String | 部门 |
| material_code | String | 物料编码 |
| material_name | String | 物料名称 |
| quantity | Float | 数量 |
| unit_price | Float | 单价 |
| total_amount | Float | 总金额 |
| event_date | DateTime | 业务日期 |
| remarks | Text | 备注 |

### FinancialVoucher（财务凭证）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| voucher_no | String | 凭证编号（唯一） |
| business_event_id | Integer | 关联业务事件 ID |
| account_code | String | 科目代码 |
| account_name | String | 科目名称 |
| debit_amount | Float | 借方金额 |
| credit_amount | Float | 贷方金额 |
| voucher_date | DateTime | 凭证日期 |
| summary | Text | 摘要 |

### Budget（预算）

| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| department | String | 部门 |
| fiscal_year | Integer | 会计年度 |
| fiscal_period | Integer | 会计期间 |
| total_budget | Float | 预算总额 |

## 业务流程

### 预算拦截机制

`
业务事件提交
    |
    v
检查预算余额 ---- 余额不足 --> 拦截！抛出异常，事件不入库
    |
    | 余额充足
    v
保存业务事件
    |
    v
读取凭证配置 (voucher_config.json)
    |
    v
自动生成借方凭证 + 贷方凭证
    |
    v
提交事务，返回结果
`

### 凭证科目映射

默认映射（生产领料场景）：

| 方向 | 科目代码 | 科目名称 |
|------|----------|----------|
| 借方 | 5401 | 生产成本 |
| 贷方 | 1403 | 原材料 |

支持通过前端「凭证配置」页面或 API 动态修改，修改后无需重启服务。

内置科目模板：

| 模板名称 | 借方科目 | 贷方科目 |
|----------|----------|----------|
| 生产领料 | 5401 生产成本 | 1403 原材料 |
| 制造费用 | 5101 制造费用 | 1403 原材料 |
| 管理费用 | 6602 管理费用 | 2211 应付职工薪酬 |
| 销售费用 | 6601 销售费用 | 1002 银行存款 |

## 常见问题

**Q: 前端页面打开后没有数据？**

A: 请先运行 python init_db.py 初始化数据库。

**Q: 如何重置数据库？**

A: 删除 udget_control.db 文件后重新运行 python init_db.py。

**Q: 后端 API 报 404？**

A: 确认后端服务已启动，访问 http://localhost:8000/docs 查看可用接口。

**Q: 如何修改预算金额？**

A: 通过 API POST /budgets/ 创建新的预算记录，系统自动使用最新的预算。
