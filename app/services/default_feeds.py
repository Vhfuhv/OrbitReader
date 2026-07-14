import logging
import threading

from app.config import Config
from app.extensions import db
from app.models import Feed

logger = logging.getLogger(__name__)


DEFAULT_FEEDS = (
    {
        'title': '\u962e\u4e00\u5cf0\u7684\u7f51\u7edc\u65e5\u5fd7',
        'url': 'https://www.ruanyifeng.com/blog/atom.xml',
        'site_url': 'https://www.ruanyifeng.com/blog/',
        'description': '\u79d1\u6280\u4e0e\u4e92\u8054\u7f51\u5199\u4f5c',
        'category': '\u63a8\u8350',
    },
)


def _fetch_created_feeds(app, feed_ids):
    from app.services.scheduler import fetch_feed

    with app.app_context():
        for feed_id in feed_ids:
            feed = db.session.get(Feed, feed_id)
            if not feed:
                continue
            fetch_feed(feed)


def seed_default_feeds(app):
    created_feed_ids = []

    for feed_data in DEFAULT_FEEDS:
        if Feed.query.filter_by(url=feed_data['url']).first():
            continue

        feed = Feed(**feed_data)
        db.session.add(feed)
        db.session.flush()
        created_feed_ids.append(feed.id)

    db.session.commit()

    if not created_feed_ids or not Config.FETCH_DEFAULT_FEEDS_ON_FIRST_RUN:
        return

    thread = threading.Thread(
        target=_fetch_created_feeds,
        args=(app, created_feed_ids),
        daemon=True,
    )
    thread.start()
    logger.info("Started initial fetch for %d default feed(s)", len(created_feed_ids))
