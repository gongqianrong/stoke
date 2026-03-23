"""
数据库模型定义
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from datetime import datetime
from app.db.database import Base


class Stock(Base):
    """股票数据表"""
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), unique=True, index=True, nullable=False, comment="股票代码")
    name = Column(String(50), nullable=False, comment="股票名称")
    price = Column(Float, comment="当前价格")
    change_percent = Column(Float, comment="涨跌幅(%)")
    volume = Column(Float, comment="成交量")
    turnover = Column(Float, comment="成交额")
    market_cap = Column(Float, comment="市值")
    pe_ratio = Column(Float, comment="市盈率")
    pb_ratio = Column(Float, comment="市净率")
    industry = Column(String(50), comment="所属行业")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    def __repr__(self):
        return f"<Stock(symbol={self.symbol}, name={self.name}, price={self.price})>"


class CrawlStatus(Base):
    """爬虫状态表"""
    __tablename__ = "crawl_status"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(String(50), unique=True, index=True, comment="任务ID")
    status = Column(String(20), comment="状态: running/success/failed")
    total_count = Column(Integer, default=0, comment="总数")
    success_count = Column(Integer, default=0, comment="成功数")
    failed_count = Column(Integer, default=0, comment="失败数")
    error_message = Column(Text, comment="错误信息")
    started_at = Column(DateTime, default=datetime.now, comment="开始时间")
    finished_at = Column(DateTime, comment="结束时间")

    def __repr__(self):
        return f"<CrawlStatus(task_id={self.task_id}, status={self.status})>"
