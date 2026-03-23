"""
API 路由定义
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from datetime import datetime

from app.db.database import get_db
from app.models.schemas import StockResponse, CrawlStatusResponse, HealthResponse
from app.models.db_models import Stock, CrawlStatus
from app.services.crawler import StockCrawler

router = APIRouter()


@router.get("/health", response_model=HealthResponse, summary="健康检查")
async def health_check(db: Session = Depends(get_db)):
    """健康检查接口"""
    try:
        # 检查数据库连接
        db.execute(text("SELECT 1"))
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            database="connected"
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"数据库连接失败: {str(e)}")


@router.get("/stocks", response_model=List[StockResponse], summary="获取股票列表")
async def get_stocks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """获取股票列表，支持分页"""
    skip = (page - 1) * page_size
    stocks = db.query(Stock).offset(skip).limit(page_size).all()
    return stocks


@router.get("/stock/{symbol}", response_model=StockResponse, summary="获取指定股票详情")
async def get_stock(symbol: str, db: Session = Depends(get_db)):
    """根据股票代码获取详细信息"""
    stock = db.query(Stock).filter(Stock.symbol == symbol).first()
    if not stock:
        raise HTTPException(status_code=404, detail=f"股票 {symbol} 不存在")
    return stock


@router.post("/crawl", summary="手动触发采集任务")
async def trigger_crawl(
    url: Optional[str] = Query(None, description="目标 URL，默认为同花顺 A 股列表"),
    db: Session = Depends(get_db)
):
    """手动触发一次股票数据采集"""
    try:
        crawler = StockCrawler(db)
        task_id = crawler.crawl_stock_list(url) if url else crawler.crawl_stock_list()
        crawler.close()
        return {"task_id": task_id, "message": "采集任务已启动"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"采集任务启动失败: {str(e)}")


@router.get("/crawl/status", response_model=CrawlStatusResponse, summary="查看最近一次采集状态")
async def get_crawl_status(db: Session = Depends(get_db)):
    """获取最近一次采集任务的状态"""
    status = db.query(CrawlStatus).order_by(CrawlStatus.started_at.desc()).first()
    if not status:
        raise HTTPException(status_code=404, detail="未找到采集记录")
    return status


@router.get("/search", response_model=List[StockResponse], summary="搜索股票")
async def search_stocks(
    q: str = Query(..., description="搜索关键词（股票代码或名称）"),
    db: Session = Depends(get_db)
):
    """根据股票代码或名称搜索股票"""
    stocks = db.query(Stock).filter(
        (Stock.symbol.like(f"%{q}%")) | (Stock.name.like(f"%{q}%"))
    ).limit(50).all()
    return stocks
