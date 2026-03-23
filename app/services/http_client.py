"""
HTTP 请求客户端封装
"""
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
import logging
import time
from typing import Optional

logger = logging.getLogger(__name__)


class HTTPClient:
    """HTTP 请求客户端，封装请求头、重试、限速等功能"""

    def __init__(self, delay: float = 1.0):
        """
        初始化 HTTP 客户端
        :param delay: 请求间隔时间（秒）
        """
        self.delay = delay
        self.last_request_time = 0
        self.session = requests.Session()

        # 设置默认请求头，模拟真实浏览器
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Referer': 'https://data.10jqka.com.cn/'
        })

    def _rate_limit(self):
        """限速控制"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        if time_since_last_request < self.delay:
            time.sleep(self.delay - time_since_last_request)
        self.last_request_time = time.time()

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def get(self, url: str, params: Optional[dict] = None, timeout: int = 30) -> requests.Response:
        """
        发送 GET 请求，带重试机制
        :param url: 请求 URL
        :param params: 请求参数
        :param timeout: 超时时间
        :return: Response 对象
        """
        self._rate_limit()
        logger.info(f"请求 URL: {url}")

        try:
            response = self.session.get(url, params=params, timeout=timeout)
            response.raise_for_status()
            logger.info(f"请求成功: {url}, 状态码: {response.status_code}")
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"请求失败: {url}, 错误: {str(e)}")
            raise

    def close(self):
        """关闭会话"""
        self.session.close()
