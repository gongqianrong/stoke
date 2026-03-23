# 股票数据采集 Web API 服务

一个基于 FastAPI 的股票数据采集和查询服务，从同花顺数据中心（data.10jqka.com.cn）采集股票数据，并通过 RESTful API 提供查询服务。

## 项目特点

- ✅ 使用 FastAPI 构建高性能 Web API
- ✅ 采集模块与 API 模块分层设计
- ✅ SQLite 数据库存储（易于迁移到 MySQL/PostgreSQL）
- ✅ 完整的异常处理和重试机制
- ✅ 请求限速和反爬虫对策
- ✅ 详细的日志记录
- ✅ 自动 API 文档（Swagger UI）

## 项目结构

```
stock-crawler/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI 应用入口
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # API 路由定义
│   ├── services/
│   │   ├── __init__.py
│   │   ├── http_client.py      # HTTP 请求封装
│   │   ├── crawler.py          # 爬虫逻辑
│   │   └── parser.py           # 数据解析
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py          # Pydantic 模型
│   │   └── db_models.py        # SQLAlchemy 模型
│   └── db/
│       ├── __init__.py
│       └── database.py         # 数据库连接
├── data/                        # 数据库文件目录
├── logs/                        # 日志目录
├── requirements.txt
└── README.md
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行服务

```bash
# 开发模式运行
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式运行
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

服务启动后访问：
- API 文档：http://localhost:8000/docs
- ReDoc 文档：http://localhost:8000/redoc

## API 接口说明

### 1. 健康检查
```bash
curl http://localhost:8000/api/v1/health
```

### 2. 获取股票列表（分页）
```bash
curl "http://localhost:8000/api/v1/stocks?page=1&page_size=20"
```

### 3. 获取指定股票详情
```bash
curl http://localhost:8000/api/v1/stock/600000
```

### 4. 手动触发采集任务
```bash
curl -X POST http://localhost:8000/api/v1/crawl
```

### 5. 查看最近一次采集状态
```bash
curl http://localhost:8000/api/v1/crawl/status
```

### 6. 搜索股票
```bash
curl "http://localhost:8000/api/v1/search?q=平安"
```

## 数据库结构

### stocks 表
- id: 主键
- symbol: 股票代码
- name: 股票名称
- price: 当前价格
- change_percent: 涨跌幅(%)
- volume: 成交量
- turnover: 成交额
- market_cap: 市值
- pe_ratio: 市盈率
- pb_ratio: 市净率
- industry: 所属行业
- created_at: 创建时间
- updated_at: 更新时间

### crawl_status 表
- id: 主键
- task_id: 任务ID
- status: 状态（running/success/failed）
- total_count: 总数
- success_count: 成功数
- failed_count: 失败数
- error_message: 错误信息
- started_at: 开始时间
- finished_at: 结束时间

## 技术栈

- **Web 框架**: FastAPI 0.109.0
- **HTTP 请求**: requests 2.31.0
- **HTML 解析**: BeautifulSoup4 4.12.3 + lxml 5.1.0
- **数据库**: SQLite + SQLAlchemy 2.0.25
- **重试机制**: tenacity 8.2.3
- **数据验证**: Pydantic 2.5.3

## 扩展建议

### 1. 添加更多数据源
在 `app/services/parser.py` 中添加新的解析方法：
- 资金流向数据
- 龙虎榜数据
- 财务指标数据
- 板块数据

### 2. 定时任务
使用 APScheduler 或 Celery 实现定时采集：
```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()
scheduler.add_job(crawl_task, 'cron', hour=9, minute=30)
scheduler.start()
```

### 3. 数据库迁移
迁移到 PostgreSQL/MySQL：
```python
# 修改 app/db/database.py 中的 DATABASE_URL
DATABASE_URL = "postgresql://user:password@localhost/stockdb"
# 或
DATABASE_URL = "mysql+pymysql://user:password@localhost/stockdb"
```

### 4. 缓存优化
添加 Redis 缓存提升查询性能：
```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend
```

### 5. 异步采集
使用 asyncio + aiohttp 提升采集效率：
```python
import aiohttp
import asyncio
```

## 注意事项

⚠️ **重要提示**：

1. **遵守网站条款**: 使用本项目前请仔细阅读目标网站的 robots.txt 和使用条款
2. **合理使用**: 请勿频繁请求，建议设置合理的请求间隔（默认 1 秒）
3. **数据用途**: 采集的数据仅供个人学习和研究使用，不得用于商业用途
4. **反爬风险**: 目标网站可能存在反爬机制，如遇到 IP 封禁请降低请求频率
5. **数据准确性**: 采集的数据可能存在延迟或不准确，请以官方数据为准
6. **法律责任**: 使用本项目产生的任何法律问题由使用者自行承担

## 许可证

MIT License

## 联系方式

如有问题或建议，欢迎提交 Issue。

