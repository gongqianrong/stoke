"""
股票数据爬虫
"""
import logging
from typing import List, Dict, Optional
from datetime import datetime
import uuid
from app.services.http_client import HTTPClient
from app.services.parser import StockParser
from app.models.db_models import Stock, CrawlStatus
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class StockCrawler:
    """股票数据爬虫"""

    def __init__(self, db: Session):
        """
        初始化爬虫
        :param db: 数据库会话
        """
        self.db = db
        self.http_client = HTTPClient(delay=1.0)
        self.parser = StockParser()

    def crawl_stock_list(self, url: str = "https://data.10jqka.com.cn/market/index/board/a/") -> str:
        """
        爬取股票列表
        :param url: 目标 URL
        :return: 任务 ID
        """
        task_id = str(uuid.uuid4())[:8]
        logger.info(f"开始爬取任务: {task_id}")

        # 创建爬取状态记录
        crawl_status = CrawlStatus(
            task_id=task_id,
            status="running",
            started_at=datetime.now()
        )
        self.db.add(crawl_status)
        self.db.commit()

        try:
            # 发送请求
            response = self.http_client.get(url)
            html = response.text

            # 解析数据
            stocks_data = self.parser.parse_stock_list(html)

            # 保存到数据库
            success_count = 0
            failed_count = 0

            for stock_data in stocks_data:
                try:
                    # 检查股票是否已存在
                    existing_stock = self.db.query(Stock).filter(Stock.symbol == stock_data['symbol']).first()

                    if existing_stock:
                        # 更新现有股票数据
                        for key, value in stock_data.items():
                            setattr(existing_stock, key, value)
                    else:
                        # 创建新股票记录
                        new_stock = Stock(**stock_data)
                        self.db.add(new_stock)

                    self.db.commit()
                    success_count += 1

                except Exception as e:
                    logger.error(f"保存股票数据失败: {stock_data.get('symbol')}, 错误: {str(e)}")
                    self.db.rollback()
                    failed_count += 1

            # 更新爬取状态
            crawl_status.status = "success"
            crawl_status.total_count = len(stocks_data)
            crawl_status.success_count = success_count
            crawl_status.failed_count = failed_count
            crawl_status.finished_at = datetime.now()
            self.db.commit()

            logger.info(f"爬取任务完成: {task_id}, 成功: {success_count}, 失败: {failed_count}")

        except Exception as e:
            logger.error(f"爬取任务失败: {task_id}, 错误: {str(e)}")
            crawl_status.status = "failed"
            crawl_status.error_message = str(e)
            crawl_status.finished_at = datetime.now()
            self.db.commit()

        return task_id

    def close(self):
        """关闭 HTTP 客户端"""
        self.http_client.close()
