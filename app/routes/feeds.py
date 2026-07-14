from datetime import datetime

from flask import Blueprint, request, jsonify

from app.extensions import db
from app.models import Feed, Article
from app.services.feed_parser import parse_feed
from app.services.scheduler import fetch_feed

feeds_bp = Blueprint('feeds', __name__)


@feeds_bp.route('', methods=['GET'])
def list_feeds():
    feeds = Feed.query.order_by(Feed.category, Feed.title).all()
    return jsonify([f.to_dict() for f in feeds])


@feeds_bp.route('', methods=['POST'])
def add_feed():
    data = request.get_json() or {}
    url = data.get('url', '').strip()
    category = data.get('category', '').strip() or '默认'

    if not url:
        return jsonify({'error': 'URL 不能为空'}), 400

    if Feed.query.filter_by(url=url).first():
        return jsonify({'error': '该订阅源已存在'}), 400

    try:
        feed_info, entries = parse_feed(url)
    except Exception as e:
        return jsonify({'error': f'解析失败: {e}'}), 400

    if not feed_info:
        return jsonify({'error': '无法解析 RSS 源，请检查 URL'}), 400

    feed = Feed(
        title=feed_info['title'] or url,
        url=url,
        description=feed_info.get('description', ''),
        site_url=feed_info.get('site_url', ''),
        category=category,
        last_fetched=datetime.utcnow(),
    )
    db.session.add(feed)
    db.session.flush()  # 获取 feed.id

    # 保存初始文章
    for entry in entries:
        if not entry['url']:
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

    db.session.commit()
    return jsonify(feed.to_dict()), 201


@feeds_bp.route('/<int:feed_id>', methods=['PUT'])
def update_feed(feed_id):
    feed = db.get_or_404(Feed, feed_id)
    data = request.get_json() or {}

    if 'title' in data:
        feed.title = data['title']
    if 'category' in data:
        feed.category = data['category'] or '默认'
    if 'description' in data:
        feed.description = data['description']

    db.session.commit()
    return jsonify(feed.to_dict())


@feeds_bp.route('/<int:feed_id>', methods=['DELETE'])
def delete_feed(feed_id):
    feed = db.get_or_404(Feed, feed_id)
    db.session.delete(feed)
    db.session.commit()
    return jsonify({'message': '删除成功'})


@feeds_bp.route('/<int:feed_id>/refresh', methods=['POST'])
def refresh_feed_route(feed_id):
    feed = db.get_or_404(Feed, feed_id)
    new_count = fetch_feed(feed)
    return jsonify({
        'message': f'刷新成功，新增 {new_count} 篇文章',
        'new_count': new_count,
    })


@feeds_bp.route('/refresh-all', methods=['POST'])
def refresh_all():
    feeds = Feed.query.all()
    total_new = 0
    errors = []

    for feed in feeds:
        try:
            total_new += fetch_feed(feed)
        except Exception as e:
            errors.append(f'{feed.title}: {e}')

    return jsonify({
        'message': f'刷新完成，共新增 {total_new} 篇文章',
        'new_count': total_new,
        'errors': errors,
    })


@feeds_bp.route('/categories', methods=['GET'])
def list_categories():
    results = Feed.query.with_entities(Feed.category).distinct().all()
    return jsonify([r[0] for r in results])
