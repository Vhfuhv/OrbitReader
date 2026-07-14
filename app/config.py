import os
import sys

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


def _get_data_dir():
    configured = os.environ.get('RSS_READER_DATA_DIR')
    if configured:
        return configured

    if getattr(sys, 'frozen', False):
        appdata = os.environ.get('APPDATA') or os.path.expanduser('~')
        return os.path.join(appdata, 'OrbitReader')

    return BASE_DIR


def _get_database_path():
    data_dir = _get_data_dir()
    os.makedirs(data_dir, exist_ok=True)
    return os.path.join(data_dir, 'rssreader.db')


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'rss-reader-dev-secret')
    SQLITE_DATABASE_PATH = _get_database_path()
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        f'sqlite:///{SQLITE_DATABASE_PATH}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # 定时抓取间隔（分钟）
    SCHEDULER_FETCH_INTERVAL_MINUTES = 30

    # 每个订阅源最多保留文章数
    MAX_ARTICLES_PER_FEED = 200
    READ_ARTICLE_RETENTION_DAYS = 30

    # RSS fetch safety limits
    FEED_FETCH_TIMEOUT_SECONDS = 10
    FEED_FETCH_RETRIES = 2
    FEED_FETCH_MAX_BYTES = 5 * 1024 * 1024
    FEED_FETCH_USER_AGENT = 'OrbitReader/1.0 (+https://localhost)'
    FETCH_DEFAULT_FEEDS_ON_FIRST_RUN = (
        os.environ.get('ORBIT_READER_FETCH_DEFAULT_FEEDS', '1') != '0'
    )
