from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse


ALLOWED_TAGS = {
    'a', 'blockquote', 'br', 'code', 'del', 'em', 'h1', 'h2', 'h3',
    'h4', 'h5', 'h6', 'hr', 'img', 'li', 'ol', 'p', 'pre', 's',
    'strong', 'table', 'tbody', 'td', 'th', 'thead', 'tr', 'u', 'ul',
}

ALLOWED_ATTRS = {
    'a': {'href', 'title'},
    'img': {'alt', 'height', 'src', 'title', 'width'},
    'td': {'colspan', 'rowspan'},
    'th': {'colspan', 'rowspan'},
}

VOID_TAGS = {'br', 'hr', 'img'}
SAFE_LINK_SCHEMES = {'http', 'https', 'mailto'}
SAFE_MEDIA_SCHEMES = {'http', 'https'}


def _is_safe_url(value, allowed_schemes):
    parsed = urlparse(value.strip())
    if not parsed.scheme:
        return True
    return parsed.scheme.lower() in allowed_schemes


def _clean_attrs(tag, attrs):
    allowed = ALLOWED_ATTRS.get(tag, set())
    cleaned = []
    has_href = False

    for name, value in attrs:
        name = name.lower()
        if name not in allowed or value is None:
            continue

        value = value.strip()
        if name in {'href', 'src'} and not value:
            continue
        if name == 'href' and not _is_safe_url(value, SAFE_LINK_SCHEMES):
            continue
        if name == 'src' and not _is_safe_url(value, SAFE_MEDIA_SCHEMES):
            continue
        if name in {'height', 'width', 'colspan', 'rowspan'} and not value.isdigit():
            continue

        cleaned.append(f'{name}="{escape(value, quote=True)}"')
        if name == 'href':
            has_href = True

    if tag == 'a' and has_href:
        cleaned.extend(['target="_blank"', 'rel="noopener noreferrer"'])

    return ''.join(f' {attr}' for attr in cleaned)


class _Sanitizer(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self._blocked_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in {'script', 'style', 'iframe', 'object', 'embed'}:
            self._blocked_depth += 1
            return
        if self._blocked_depth:
            return
        if tag in ALLOWED_TAGS:
            self.parts.append(f'<{tag}{_clean_attrs(tag, attrs)}>')

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        if self._blocked_depth:
            return
        if tag in ALLOWED_TAGS:
            self.parts.append(f'<{tag}{_clean_attrs(tag, attrs)}>')

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in {'script', 'style', 'iframe', 'object', 'embed'}:
            self._blocked_depth = max(0, self._blocked_depth - 1)
            return
        if self._blocked_depth:
            return
        if tag in ALLOWED_TAGS and tag not in VOID_TAGS:
            self.parts.append(f'</{tag}>')

    def handle_data(self, data):
        if not self._blocked_depth:
            self.parts.append(escape(data))

    def handle_entityref(self, name):
        if not self._blocked_depth:
            self.parts.append(f'&{name};')

    def handle_charref(self, name):
        if not self._blocked_depth:
            self.parts.append(f'&#{name};')


def sanitize_html(html):
    if not html:
        return ''

    parser = _Sanitizer()
    parser.feed(html)
    parser.close()
    return ''.join(parser.parts)
