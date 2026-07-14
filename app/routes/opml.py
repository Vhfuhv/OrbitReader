import xml.etree.ElementTree as ET
from datetime import datetime

from flask import Blueprint, request, jsonify, Response

from app.extensions import db
from app.models import Feed, Article
from app.services.feed_parser import parse_feed

opml_bp = Blueprint('opml', __name__)


@opml_bp.route('/export', methods=['GET'])
def export_opml():
    feeds = Feed.query.order_by(Feed.category, Feed.title).all()

    opml = ET.Element('opml', version='2.0')
    head = ET.SubElement(opml, 'head')
    ET.SubElement(head, 'title').text = 'RSS Reader 订阅导出'
    ET.SubElement(head, 'dateCreated').text = datetime.now().strftime(
        '%a, %d %b %Y %H:%M:%S'
    )

    body = ET.SubElement(opml, 'body')

    # 按分类分组
    categories = {}
    for feed in feeds:
        cat = feed.category or '默认'
        categories.setdefault(cat, []).append(feed)

    for cat, cat_feeds in categories.items():
        cat_elem = ET.SubElement(body, 'outline', text=cat, title=cat)
        for feed in cat_feeds:
            ET.SubElement(cat_elem, 'outline', {
                'type': 'rss',
                'text': feed.title,
                'title': feed.title,
                'xmlUrl': feed.url,
                'htmlUrl': feed.site_url or '',
            })

    xml_str = ET.tostring(opml, encoding='unicode')
    return Response(
        '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_str,
        mimetype='text/xml',
        headers={'Content-Disposition': 'attachment; filename=rss_feeds.opml'},
    )


@opml_bp.route('/import', methods=['POST'])
def import_opml():
    if 'file' not in request.files:
        return jsonify({'error': '请上传 OPML 文件'}), 400

    file = request.files['file']
    try:
        content = file.read().decode('utf-8')
        root = ET.fromstring(content)
    except ET.ParseError as e:
        return jsonify({'error': f'XML 解析失败: {e}'}), 400
    except Exception as e:
        return jsonify({'error': f'读取失败: {e}'}), 400

    imported = 0
    skipped = 0
    errors = []

    def process_outline(elem, category='默认'):
        nonlocal imported, skipped, errors

        for outline in elem.findall('outline'):
            xml_url = outline.get('xmlUrl')
            if xml_url:
                # 已存在则跳过
                if Feed.query.filter_by(url=xml_url).first():
                    skipped += 1
                    continue

                title = outline.get('title') or outline.get('text') or xml_url
                site_url = outline.get('htmlUrl', '')

                feed = Feed(
                    title=title,
                    url=xml_url,
                    site_url=site_url,
                    category=category,
                    last_fetched=datetime.utcnow(),
                )
                db.session.add(feed)
                db.session.flush()

                # 尝试抓取初始文章
                try:
                    feed_info, entries = parse_feed(xml_url)
                    if feed_info:
                        if feed_info['title']:
                            feed.title = feed_info['title']
                        feed.description = feed_info.get('description', '')
                        feed.site_url = feed_info.get('site_url', site_url)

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
                except Exception as e:
                    errors.append(f'{title}: {e}')

                db.session.commit()
                imported += 1
            else:
                # 这是一个分类文件夹
                cat_name = outline.get('title') or outline.get('text') or '默认'
                process_outline(outline, cat_name)

    body = root.find('body')
    if body:
        process_outline(body)

    return jsonify({
        'message': f'导入完成: 新增 {imported} 个, 跳过 {skipped} 个已存在',
        'imported': imported,
        'skipped': skipped,
        'errors': errors,
    })
