# Contract Audit API（企业合同 AI 智能审核后端）

基于 **FastAPI + Pydantic v2 + httpx 异步并发** 构建的企业级合同 AI 智能审核后端服务，支持合同文本上传、异步大模型风险提取、结构化输出强校验护栏（Guardrail）与全链路异常防御。

## ✨ 核心特性

- **标准五层解耦架构**：严格拆分 `main`（入口）、`routers`（路由接口层）、`schemas`（Pydantic 数据契约层）、`services`（AI 核心服务层）、`core`（环境配置层）。
- **异步非阻塞 AI 引擎**：基于 `httpx.AsyncClient` 实现异步大模型调用，内置 3 次失败重试、状态码分级处理与 Markdown JSON 外壳清洗。
- **入口层 Fail-Fast 与成本防线**：在调用按 Token 计费的大模型之前，拦截非法后缀、非 UTF-8 编码文件与空文本（统一返回 `400 Bad Request`）。
- **LLM 结构化输出强校验（Guardrail）**：使用 `Pydantic.model_validate()` 强制校验大模型输出的字段类型与业务边界（如 `total_amount >= 0`、`risk_level ∈ {高, 中, 低}`），上游异常统一捕获并返回 `502 Bad Gateway`；确定性元数据（如 `file_name`）由业务代码直接托管注入以消除幻觉。
- **Docker 一键数据库环境**：内置 `docker-compose.yml`，支持本地一键拉起 MySQL 8.0 服务（持久化挂载）。

## 📁 项目目录结构

```text
contract-audit-api/
├── main.py                  # FastAPI 应用入口与路由挂载
├── core/
│   └── config.py            # 统一加载 .env 环境变量配置
├── schemas/
│   └── contract.py          # Pydantic 强校验数据模型（ContractAuditResult）
├── services/
│   └── ai_extractor.py      # 异步 LLM 调用、3 次重试与 JSON 清洗服务
├── routers/
│   └── contract.py          # 合同审核与文件上传 RESTful 路由
├── docker-compose.yml       # 本地 MySQL 8.0 容器编排
├── .env.example             # 环境变量配置模板
├── requirements.txt         # Python 依赖清单
└── .gitignore               # Git 忽略规则（严格隔离密钥与本地环境）
```

## 🚀 快速启动

### 1. 克隆项目并创建虚拟环境
```bash
git clone <your-repo-url>
cd contract-audit-api
python -m venv .venv
# Windows PowerShell 激活
.\.venv\Scripts\Activate.ps1
# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量
复制 `.env.example` 为 `.env` 并填入你的 OpenAI 兼容接口配置：
```env
API_KEY=sk-xxxxxxxx
BASE_URL=https://your-api-base-url/v1
MODEL_NAME=your-model-name
```

### 3. 启动后端服务
```bash
uvicorn main:app --reload
```
启动后访问交互式 API 文档：`http://127.0.0.1:8000/docs`

## 📡 核心接口一览

| 方法 | 路径 | 说明 |
| :--- | :--- | :--- |
| `POST` | `/api/contracts/analyze` | 上传 `.txt` 合同文件 → 异步 AI 审核 → Pydantic 强校验 → 返回标准审核报告 JSON |
| `POST` | `/api/contracts/validate` | 独立验证合同审核报告 JSON 是否符合 Schema 规范 |
| `POST` | `/api/upload` | 测试 `.txt` 合同上传与基础文本解码统计 |
| `GET` | `/api/contracts` | 分页与按状态筛选合同列表 |
| `GET` | `/api/contracts/{contract_id}` | 按 ID 查询单份合同详情 |
