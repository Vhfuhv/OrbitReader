from datetime import datetime, timedelta

from flask import Blueprint, request, jsonify

from app.extensions import db
from app.models import Article, Feed
from app.config import Config

articles_bp = Blueprint('articles', __name__)


@articles_bp.route('', methods=['GET'])
def list_articles():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    feed_id = request.args.get('feed_id', type=int)
    category = request.args.get('category', type=str)
    is_read = request.args.get('is_read', type=str)
    is_starred = request.args.get('is_starred', type=str)

    query = Article.query.join(Feed)

    if feed_id:
        query = query.filter(Article.feed_id == feed_id)
    if category:
        query = query.filter(Feed.category == category)
    if is_read is not None:
        if is_read.lower() == 'false':
            query = query.filter(Article.is_read == False)  # noqa: E712
        elif is_read.lower() == 'true':
            query = query.filter(Article.is_read == True)  # noqa: E712
    if is_starred is not None and is_starred.lower() == 'true':
        query = query.filter(Article.is_starred == True)  # noqa: E712

    total = query.count()
    articles = query.order_by(
        Article.published_at.desc(),
        Article.created_at.desc()
    ).offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        'articles': [a.to_dict() for a in articles],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page,
    })


@articles_bp.route('/search', methods=['GET'])
def search_articles():
    q = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    if not q:
        return jsonify({
            'articles': [], 'total': 0, 'page': page,
            'per_page': per_page, 'total_pages': 0,
        })

    query = Article.query.join(Feed).filter(
        db.or_(
            Article.title.contains(q),
            Article.summary.contains(q),
            Article.content.contains(q),
        )
    )

    total = query.count()
    articles = query.order_by(
        Article.published_at.desc(),
        Article.created_at.desc()
    ).offset((page - 1) * per_page).limit(per_page).all()

    return jsonify({
        'articles': [a.to_dict() for a in articles],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_pages': (total + per_page - 1) // per_page,
    })


@articles_bp.route('/<int:article_id>', methods=['GET'])
def get_article(article_id):
    article = db.get_or_404(Article, article_id)
    return jsonify(article.to_dict(include_content=True))


@articles_bp.route('/<int:article_id>/read', methods=['PUT'])
def mark_read(article_id):
    article = db.get_or_404(Article, article_id)
    data = request.get_json() or {}
    article.is_read = data.get('is_read', True)
    db.session.commit()
    return jsonify(article.to_dict())


@articles_bp.route('/<int:article_id>/star', methods=['PUT'])
def mark_starred(article_id):
    article = db.get_or_404(Article, article_id)
    data = request.get_json() or {}
    article.is_starred = data.get('is_starred', not article.is_starred)
    db.session.commit()
    return jsonify(article.to_dict())


@articles_bp.route('/mark-all-read', methods=['PUT'])
def mark_all_read():
    data = request.get_json() or {}
    feed_id = data.get('feed_id')
    category = data.get('category')

    query = Article.query.join(Feed)
    if feed_id:
        query = query.filter(Article.feed_id == feed_id)
    if category:
        query = query.filter(Feed.category == category)

    count = query.filter(Article.is_read == False).update(  # noqa: E712
        {'is_read': True}
    )
    db.session.commit()
    return jsonify({'message': f'已标记 {count} 篇文章为已读'})


@articles_bp.route('/cleanup-read', methods=['POST'])
def cleanup_read_articles():
    data = request.get_json() or {}
    days = data.get('days', Config.READ_ARTICLE_RETENTION_DAYS)
    try:
        days = max(1, int(days))
    except (TypeError, ValueError):
        days = Config.READ_ARTICLE_RETENTION_DAYS

    cutoff = datetime.utcnow() - timedelta(days=days)
    query = Article.query.filter(
        Article.is_read == True,  # noqa: E712
        Article.is_starred == False,  # noqa: E712
        Article.created_at < cutoff,
    )
    count = query.count()
    query.delete(synchronize_session=False)
    db.session.commit()

    return jsonify({
        'message': f'Cleaned {count} read articles older than {days} days',
        'deleted': count,
        'days': days,
    })


@articles_bp.route('/stats', methods=['GET'])
def stats():
    total_feeds = Feed.query.count()
    total_articles = Article.query.count()
    unread = Article.query.filter_by(is_read=False).count()
    starred = Article.query.filter_by(is_starred=True).count()

    return jsonify({
        'total_feeds': total_feeds,
        'total_articles': total_articles,
        'unread': unread,
        'starred': starred,
    })
