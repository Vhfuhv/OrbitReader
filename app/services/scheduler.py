import logging
from datetime import datetime

from apscheduler.triggers.interval import IntervalTrigger

from app.extensions import db, scheduler
from app.config import Config

logger = logging.getLogger(__name__)


def _save_articles(feed, entries):
    """将解析到的文章存入数据库，返回新增数量"""
    from app.models import Article

    new_count = 0
    for entry in entries:
        if not entry['url']:
            continue
        exists = Article.query.filter_by(
            feed_id=feed.id, url=entry['url']
        ).first()
        if exists:
            continue
        article = Article(
            feed_id=feed.id,
            title=entry['title'],
            url=entry['url'],
            summary=entry['summary'],
            content=entry['content'],
            author=entry['author'],
            published_at=entry['published_at'],
        )
        db.session.add(article)
        new_count += 1

    # 限制每个源最大文章数
    from app.models import Article as _A
    total = _A.query.filter_by(feed_id=feed.id, is_starred=False).count()
    if total > Config.MAX_ARTICLES_PER_FEED:
        old = _A.query.filter_by(feed_id=feed.id, is_starred=False) \
            .order_by(_A.created_at.desc()) \
            .offset(Config.MAX_ARTICLES_PER_FEED).all()
        for a in old:
            db.session.delete(a)

    return new_count


def fetch_feed(feed):
    """抓取单个订阅源"""
    from app.services.feed_parser import parse_feed

    try:
        feed_info, entries = parse_feed(feed.url)
        if not feed_info:
            feed.fetch_error = '无法解析或无文章'
            feed.last_fetched = datetime.utcnow()
            db.session.commit()
            return 0

        if feed_info['title']:
            feed.title = feed_info['title']
        feed.description = feed_info.get('description', feed.description)
        feed.site_url = feed_info.get('site_url', feed.site_url)
        feed.last_fetched = datetime.utcnow()
        feed.fetch_error = ''

        new_count = _save_articles(feed, entries)
        db.session.commit()
        logger.info("  [%s] 新增 %d 篇", feed.title, new_count)
        return new_count

    except Exception as e:
        logger.error("  [%s] 抓取失败: %s", feed.title, e)
        feed.fetch_error = str(e)[:200]
        feed.last_fetched = datetime.utcnow()
        db.session.commit()
        return 0


def fetch_all_feeds(app):
    """定时任务：抓取所有订阅源"""
    with app.app_context():
        from app.models import Feed
        feeds = Feed.query.all()
        logger.info("===== 定时抓取开始，共 %d 个源 =====", len(feeds))
        total_new = 0
        for feed in feeds:
            total_new += fetch_feed(feed)
        logger.info("===== 定时抓取完成，共新增 %d 篇 =====", total_new)


def init_scheduler(app):
    """初始化并启动定时调度器"""
    if scheduler.running:
        return

    scheduler.add_job(
        func=fetch_all_feeds,
        args=[app],
        trigger=IntervalTrigger(minutes=Config.SCHEDULER_FETCH_INTERVAL_MINUTES),
        id='fetch_all_feeds',
        name='定时抓取所有RSS源',
        replace_existing=True,
    )

    scheduler.start()
    logger.info("定时任务已启动，每 %d 分钟抓取一次",
                Config.SCHEDULER_FETCH_INTERVAL_MINUTES)
