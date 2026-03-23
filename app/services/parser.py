"""
HTML 解析器
"""
from bs4 import BeautifulSoup
import logging
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)


class StockParser:
    """股票数据解析器"""

    @staticmethod
    def parse_stock_list(html: str) -> List[Dict]:
        """
        解析股票列表页面
        :param html: HTML 内容
        :return: 股票数据列表
        """
        stocks = []
        try:
            soup = BeautifulSoup(html, 'lxml')

            # 查找股票数据表格（根据实际页面结构调整选择器）
            # 这里提供一个通用的解析逻辑，实际使用时需要根据页面结构调整
            table = soup.find('table') or soup.find('tbody')

            if not table:
                logger.warning("未找到股票数据表格")
                return stocks

            rows = table.find_all('tr')[1:]  # 跳过表头

            for row in rows:
                try:
                    cols = row.find_all('td')
                    if len(cols) < 3:
                        continue

                    # 提取股票数据（根据实际页面结构调整索引）
                    stock_data = {
                        'symbol': StockParser._clean_text(cols[0].get_text()),
                        'name': StockParser._clean_text(cols[1].get_text()),
                        'price': StockParser._parse_float(cols[2].get_text()),
                        'change_percent': StockParser._parse_float(cols[3].get_text()) if len(cols) > 3 else None,
                        'volume': StockParser._parse_float(cols[4].get_text()) if len(cols) > 4 else None,
                        'turnover': StockParser._parse_float(cols[5].get_text()) if len(cols) > 5 else None,
                        'market_cap': StockParser._parse_float(cols[6].get_text()) if len(cols) > 6 else None,
                        'pe_ratio': StockParser._parse_float(cols[7].get_text()) if len(cols) > 7 else None,
                        'pb_ratio': StockParser._parse_float(cols[8].get_text()) if len(cols) > 8 else None,
                        'industry': StockParser._clean_text(cols[9].get_text()) if len(cols) > 9 else None,
                    }

                    if stock_data['symbol'] and stock_data['name']:
                        stocks.append(stock_data)

                except Exception as e:
                    logger.error(f"解析行数据失败: {str(e)}")
                    continue

            logger.info(f"成功解析 {len(stocks)} 条股票数据")

        except Exception as e:
            logger.error(f"解析股票列表失败: {str(e)}")

        return stocks

    @staticmethod
    def _clean_text(text: str) -> str:
        """清理文本内容"""
        return text.strip().replace('\n', '').replace('\r', '').replace('\t', '')

    @staticmethod
    def _parse_float(text: str) -> Optional[float]:
        """解析浮点数"""
        try:
            cleaned = text.strip().replace(',', '').replace('%', '').replace('亿', '').replace('万', '')
            return float(cleaned) if cleaned and cleaned != '-' else None
        except (ValueError, AttributeError):
            return None
