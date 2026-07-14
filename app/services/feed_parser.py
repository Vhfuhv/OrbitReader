import re
import logging
from datetime import datetime
from time import sleep
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

import feedparser

from app.config import Config
from app.services.sanitizer import sanitize_html

logger = logging.getLogger(__name__)


def _strip_html(text):
    """去除 HTML 标签"""
    if not text:
        return ''
    return re.sub(r'<[^>]+>', '', text).strip()


def _parse_date(entry):
    """从 feedparser entry 解析发布时间"""
    for attr in ('published_parsed', 'updated_parsed', 'created_parsed'):
        parsed = getattr(entry, attr, None)
        if parsed:
            try:
                return datetime(*parsed[:6])
            except (ValueError, TypeError):
                continue
    return None


def _get_content(entry):
    """获取文章正文"""
    content = ''
    if hasattr(entry, 'content') and entry.content:
        content = entry.content[0].get('value', '')
    elif hasattr(entry, 'summary'):
        content = entry.summary
    return content


def _fetch_feed_content(url):
    parsed_url = urlparse(url)
    if parsed_url.scheme not in {'http', 'https'}:
        raise ValueError('Only http and https feed URLs are supported')

    request = Request(
        url,
        headers={
            'User-Agent': Config.FEED_FETCH_USER_AGENT,
            'Accept': 'application/rss+xml, application/atom+xml, application/xml, text/xml, */*',
        },
    )
    attempts = Config.FEED_FETCH_RETRIES + 1
    last_error = None

    for attempt in range(attempts):
        try:
            with urlopen(request, timeout=Config.FEED_FETCH_TIMEOUT_SECONDS) as response:
                content = response.read(Config.FEED_FETCH_MAX_BYTES + 1)
                if len(content) > Config.FEED_FETCH_MAX_BYTES:
                    raise ValueError('Feed response is too large')
                return content
        except (TimeoutError, URLError, OSError, ValueError) as exc:
            last_error = exc
            if attempt < attempts - 1:
                sleep(0.5 * (attempt + 1))

    raise RuntimeError(f'Failed to fetch feed after {attempts} attempts: {last_error}')


def parse_feed(url):
    """
    解析 RSS/Atom 源
    返回: (feed_info dict, entries list)
    """
    content_bytes = _fetch_feed_content(url)
    parsed = feedparser.parse(content_bytes)

    if parsed.bozo and parsed.bozo_exception:
        logger.warning("Feed 解析警告 %s: %s", url, parsed.bozo_exception)

    if not parsed.entries:
        return None, []

    feed_info = {
        'title': parsed.feed.get('title', urlparse(url).netloc),
        'description': _strip_html(parsed.feed.get('description', '')),
        'site_url': parsed.feed.get('link', ''),
    }

    entries = []
    for entry in parsed.entries:
        content = sanitize_html(_get_content(entry))
        summary = ''
        if hasattr(entry, 'summary') and entry.summary:
            summary = _strip_html(entry.summary)[:500]
        elif content:
            summary = _strip_html(content)[:500]

        entries.append({
            'title': entry.get('title', '无标题'),
            'url': entry.get('link', ''),
            'summary': summary,
            'content': content,
            'author': entry.get('author', ''),
            'published_at': _parse_date(entry),
        })

    return feed_info, entries
