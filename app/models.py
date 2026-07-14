from datetime import datetime
from app.extensions import db
from app.services.sanitizer import sanitize_html


class Feed(db.Model):
    __tablename__ = 'feeds'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    url = db.Column(db.String(500), nullable=False, unique=True)
    description = db.Column(db.Text, default='')
    category = db.Column(db.String(100), default='默认')
    site_url = db.Column(db.String(500), default='')
    last_fetched = db.Column(db.DateTime, nullable=True)
    fetch_error = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    articles = db.relationship(
        'Article', backref='feed', lazy='dynamic',
        cascade='all, delete-orphan'
    )

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'url': self.url,
            'description': self.description,
            'category': self.category,
            'site_url': self.site_url,
            'last_fetched': self.last_fetched.isoformat() if self.last_fetched else None,
            'fetch_error': self.fetch_error,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'article_count': self.articles.count(),
            'unread_count': self.articles.filter_by(is_read=False).count(),
        }


class Article(db.Model):
    __tablename__ = 'articles'

    id = db.Column(db.Integer, primary_key=True)
    feed_id = db.Column(db.Integer, db.ForeignKey('feeds.id'), nullable=False)
    title = db.Column(db.String(500), nullable=False)
    url = db.Column(db.String(1000), nullable=False)
    summary = db.Column(db.Text, default='')
    content = db.Column(db.Text, default='')
    author = db.Column(db.String(200), default='')
    published_at = db.Column(db.DateTime, nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    is_starred = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('feed_id', 'url', name='unique_feed_url'),
    )

    def to_dict(self, include_content=False):
        data = {
            'id': self.id,
            'feed_id': self.feed_id,
            'feed_title': self.feed.title if self.feed else '',
            'feed_category': self.feed.category if self.feed else '',
            'title': self.title,
            'url': self.url,
            'summary': self.summary[:500] + '...' if len(self.summary) > 500 else self.summary,
            'author': self.author,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'is_read': self.is_read,
            'is_starred': self.is_starred,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
        if include_content:
            data['content'] = sanitize_html(self.content)
        return data
