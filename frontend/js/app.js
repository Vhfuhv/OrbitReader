const TEXT = {
    requestFailed: '\u8bf7\u6c42\u5931\u8d25',
    defaultCategory: '\u9ed8\u8ba4',
    articles: '\u6587\u7ae0\u5217\u8868',
    allArticles: '\u5168\u90e8\u6587\u7ae0',
    unreadArticles: '\u672a\u8bfb\u6587\u7ae0',
    starredArticles: '\u6536\u85cf\u6587\u7ae0',
    searchResults: '\u641c\u7d22\u7ed3\u679c',
    currentFeed: '\u5f53\u524d\u8ba2\u9605',
    feed: '\u8ba2\u9605\u6e90',
    noFeeds: '\u8fd8\u6ca1\u6709\u8ba2\u9605\u6e90',
    noArticles: '\u6682\u65e0\u6587\u7ae0',
    noMatches: '\u6ca1\u6709\u5339\u914d\u7684\u6587\u7ae0',
    noSummary: '\u65e0\u6458\u8981',
    noContent: '\u65e0\u5185\u5bb9',
    excerptOnlyTitle: 'RSS \u53ea\u63d0\u4f9b\u6458\u8981',
    excerptOnlyBody: '\u8fd9\u4e2a\u8ba2\u9605\u6e90\u6ca1\u6709\u5728 RSS \u91cc\u63d0\u4f9b\u5168\u6587\uff0c\u9700\u8981\u6253\u5f00\u539f\u6587\u9605\u8bfb\u5b8c\u6574\u5185\u5bb9\u3002',
    readOriginal: '\u9605\u8bfb\u539f\u6587',
    loadingFailed: '\u52a0\u8f7d\u5931\u8d25',
    loadFeedsFailed: '\u52a0\u8f7d\u8ba2\u9605\u6e90\u5931\u8d25',
    refreshDone: '\u5237\u65b0\u5b8c\u6210',
    refreshFailed: '\u5237\u65b0\u5931\u8d25',
    neverFetched: '\u5c1a\u672a\u5237\u65b0',
    lastFetchedPrefix: '\u4e0a\u6b21 ',
    fetchError: '\u5237\u65b0\u5931\u8d25',
    justNow: '\u521a\u521a',
    minutesAgo: '\u5206\u949f\u524d',
    hoursAgo: '\u5c0f\u65f6\u524d',
    daysAgo: '\u5929\u524d',
    deleteConfirmPrefix: '\u786e\u5b9a\u5220\u9664\u300c',
    deleteConfirmSuffix: '\u300d\u53ca\u5176\u6240\u6709\u6587\u7ae0\uff1f',
    deleteDone: '\u5220\u9664\u6210\u529f',
    deleteFailed: '\u5220\u9664\u5931\u8d25',
    titleRequired: '\u8bf7\u8f93\u5165\u8ba2\u9605\u6e90\u6807\u9898',
    saveBusy: '\u4fdd\u5b58\u4e2d...',
    saveDone: '\u8ba2\u9605\u6e90\u5df2\u66f4\u65b0',
    saveFailed: '\u4fdd\u5b58\u5931\u8d25',
    urlRequired: '\u8bf7\u8f93\u5165 RSS \u5730\u5740',
    addBusy: '\u6dfb\u52a0\u4e2d...',
    addDone: '\u8ba2\u9605\u6210\u529f',
    addFailed: '\u6dfb\u52a0\u5931\u8d25',
    markDoneFailed: '\u64cd\u4f5c\u5931\u8d25',
    fileRequired: '\u8bf7\u9009\u62e9\u6587\u4ef6',
    importBusy: '\u5bfc\u5165\u4e2d...',
    importFailed: '\u5bfc\u5165\u5931\u8d25',
    cleanup: '\u6e05\u7406',
    cleanupBusy: '\u6e05\u7406\u4e2d...',
    cleanupDone: '\u6e05\u7406\u5b8c\u6210',
    cleanupFailed: '\u6e05\u7406\u5931\u8d25',
    shortcutHelp: 'J/K \u4e0a\u4e0b\u9009\u62e9\u3001Enter \u6253\u5f00\u3001Esc \u8fd4\u56de\u3001S \u6536\u85cf\u3001M \u5df2\u8bfb',
    previousPage: '\u4e0a\u4e00\u9875',
    nextPage: '\u4e0b\u4e00\u9875',
    searchPrefix: '\u641c\u7d22\uff1a',
    add: '\u6dfb\u52a0',
    save: '\u4fdd\u5b58',
    refreshAll: '\u5237\u65b0',
    import: '\u5bfc\u5165',
    edit: '\u7f16\u8f91',
    close: '\u5173\u95ed',
};

const API = {
    async request(url, options = {}) {
        const response = await fetch(url, options);
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(data.error || `${TEXT.requestFailed}: ${response.status}`);
        }
        return data;
    },
    get(url) {
        return this.request(url);
    },
    post(url, body) {
        return this.request(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body || {}),
        });
    },
    put(url, body) {
        return this.request(url, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body || {}),
        });
    },
    delete(url) {
        return this.request(url, { method: 'DELETE' });
    },
};

const state = {
    filter: 'all',
    feedId: null,
    feedTitle: '',
    page: 1,
    perPage: 10,
    searchQuery: '',
    currentArticle: null,
    articles: [],
    selectedArticleIndex: -1,
    editingFeed: null,
};

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

function showToast(msg, type = '') {
    const toast = $('#toast');
    toast.textContent = msg;
    toast.className = `toast ${type}`.trim();
    setTimeout(() => toast.classList.add('hidden'), 3000);
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(value) {
    if (!value) return '';
    return new Date(value).toLocaleDateString('zh-CN', {
        month: 'short',
        day: 'numeric',
    });
}

function formatRelativeTime(value) {
    if (!value) return TEXT.neverFetched;
    const time = new Date(value).getTime();
    if (Number.isNaN(time)) return TEXT.neverFetched;

    const diffMinutes = Math.max(0, Math.floor((Date.now() - time) / 60000));
    if (diffMinutes < 1) return TEXT.justNow;
    if (diffMinutes < 60) return `${diffMinutes} ${TEXT.minutesAgo}`;

    const diffHours = Math.floor(diffMinutes / 60);
    if (diffHours < 24) return `${diffHours} ${TEXT.hoursAgo}`;

    return `${Math.floor(diffHours / 24)} ${TEXT.daysAgo}`;
}

function getFeedHealth(feed) {
    if (feed.fetch_error) {
        return {
            className: 'error',
            label: TEXT.fetchError,
            title: feed.fetch_error,
        };
    }
    if (!feed.last_fetched) {
        return {
            className: 'idle',
            label: TEXT.neverFetched,
            title: TEXT.neverFetched,
        };
    }
    const lastFetched = formatRelativeTime(feed.last_fetched);
    return {
        className: 'ok',
        label: `${TEXT.lastFetchedPrefix}${lastFetched}`,
        title: `${TEXT.lastFetchedPrefix}${lastFetched}`,
    };
}

function updateViewTitle() {
    const title = $('#view-title');
    const kicker = $('#view-kicker');

    if (state.searchQuery) {
        title.textContent = `${TEXT.searchPrefix}${state.searchQuery}`;
        kicker.textContent = TEXT.searchResults;
        return;
    }

    if (state.feedId) {
        title.textContent = state.feedTitle || TEXT.feed;
        kicker.textContent = TEXT.currentFeed;
        return;
    }

    const labels = {
        all: TEXT.allArticles,
        unread: TEXT.unreadArticles,
        starred: TEXT.starredArticles,
    };
    title.textContent = labels[state.filter] || TEXT.allArticles;
    kicker.textContent = TEXT.articles;
}

async function loadStats() {
    try {
        const data = await API.get('/api/articles/stats');
        $('#stat-total').textContent = data.total_articles;
        $('#stat-unread').textContent = data.unread;
        $('#stat-starred').textContent = data.starred;
    } catch (e) {
        console.error('load stats failed', e);
    }
}

async function loadFeeds() {
    try {
        const feeds = await API.get('/api/feeds');
        renderFeeds(feeds);
    } catch (e) {
        console.error('load feeds failed', e);
        showToast(TEXT.loadFeedsFailed, 'error');
    }
}

function renderFeeds(feeds) {
    const container = $('#feed-list');
    container.innerHTML = '';

    if (!feeds.length) {
        container.innerHTML = `<div class="feed-empty">${TEXT.noFeeds}</div>`;
        return;
    }

    const groups = {};
    feeds.forEach((feed) => {
        const category = feed.category || TEXT.defaultCategory;
        if (!groups[category]) groups[category] = [];
        groups[category].push(feed);
    });

    Object.keys(groups).sort().forEach((category) => {
        const categoryDiv = document.createElement('div');
        categoryDiv.className = 'feed-category';
        categoryDiv.textContent = category;
        container.appendChild(categoryDiv);

        groups[category].forEach((feed) => {
            const health = getFeedHealth(feed);
            const item = document.createElement('div');
            item.className = 'feed-item';
            if (state.feedId === feed.id) item.classList.add('active');
            item.innerHTML = `
                <button class="feed-select" title="${escapeHtml(feed.title)}">
                    <span class="feed-title-row">
                        <span class="feed-status ${health.className}" title="${escapeHtml(health.title)}"></span>
                        <span class="feed-name">${escapeHtml(feed.title)}</span>
                        ${feed.unread_count > 0 ? `<span class="feed-count">${feed.unread_count}</span>` : ''}
                    </span>
                    <span class="feed-health-text ${health.className}" title="${escapeHtml(health.title)}">${escapeHtml(health.label)}</span>
                </button>
                <div class="feed-tools">
                    <button class="feed-refresh" title="${TEXT.refreshAll}" aria-label="${TEXT.refreshAll}">R</button>
                    <button class="feed-edit" title="${TEXT.edit}" aria-label="${TEXT.edit}">${TEXT.edit}</button>
                    <button class="feed-delete" title="${TEXT.deleteDone}" aria-label="${TEXT.deleteDone}">x</button>
                </div>
            `;

            item.querySelector('.feed-select').addEventListener('click', () => selectFeed(feed));
            item.querySelector('.feed-refresh').addEventListener('click', () => refreshFeed(feed));
            item.querySelector('.feed-edit').addEventListener('click', () => openEditFeedModal(feed));
            item.querySelector('.feed-delete').addEventListener('click', () => deleteFeed(feed));
            container.appendChild(item);
        });
    });
}

async function refreshFeed(feed) {
    try {
        const res = await API.post(`/api/feeds/${feed.id}/refresh`);
        showToast(res.message || TEXT.refreshDone, 'success');
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.refreshFailed, 'error');
    }
}

async function deleteFeed(feed) {
    if (!confirm(`${TEXT.deleteConfirmPrefix}${feed.title}${TEXT.deleteConfirmSuffix}`)) return;
    try {
        await API.delete(`/api/feeds/${feed.id}`);
        showToast(TEXT.deleteDone, 'success');
        if (state.feedId === feed.id) {
            state.feedId = null;
            state.feedTitle = '';
        }
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.deleteFailed, 'error');
    }
}

function openEditFeedModal(feed) {
    state.editingFeed = feed;
    $('#edit-feed-url-input').value = feed.url || '';
    $('#edit-feed-title-input').value = feed.title || '';
    $('#edit-feed-category-input').value = feed.category || TEXT.defaultCategory;
    $('#edit-feed-description-input').value = feed.description || '';
    $('#edit-feed-modal').classList.remove('hidden');
    $('#edit-feed-title-input').focus();
}

function selectFeed(feed) {
    if (state.feedId === feed.id) {
        state.feedId = null;
        state.feedTitle = '';
    } else {
        state.feedId = feed.id;
        state.feedTitle = feed.title;
    }
    state.filter = 'all';
    state.page = 1;
    updateFilterUI();
    updateViewTitle();
    loadFeeds();
    loadArticles();
}

function updateFilterUI() {
    $$('.stat-item').forEach((el) => {
        el.classList.toggle('active', el.dataset.filter === state.filter && !state.feedId);
    });
}

async function loadArticles() {
    const list = $('#article-list');
    list.innerHTML = '<div class="loading"><div class="spinner"></div></div>';
    updateViewTitle();

    let url;
    if (state.searchQuery) {
        url = `/api/articles/search?q=${encodeURIComponent(state.searchQuery)}&page=${state.page}&per_page=${state.perPage}`;
    } else {
        const params = new URLSearchParams({ page: state.page, per_page: state.perPage });
        if (state.feedId) params.set('feed_id', state.feedId);
        if (state.filter === 'unread') params.set('is_read', 'false');
        if (state.filter === 'starred') params.set('is_starred', 'true');
        url = `/api/articles?${params}`;
    }

    try {
        const data = await API.get(url);
        renderArticles(data);
        renderPagination(data);
    } catch (e) {
        list.innerHTML = `<div class="empty-state"><p>${TEXT.loadingFailed}</p></div>`;
    }
}

function renderArticles(data) {
    const list = $('#article-list');
    state.articles = data.articles || [];
    if (!state.articles.some((article) => article.id === state.currentArticle?.id)) {
        state.selectedArticleIndex = state.articles.length ? 0 : -1;
    } else {
        state.selectedArticleIndex = state.articles.findIndex((article) => article.id === state.currentArticle.id);
    }

    if (!data.articles || data.articles.length === 0) {
        list.innerHTML = `<div class="empty-state"><p>${state.searchQuery ? TEXT.noMatches : TEXT.noArticles}</p></div>`;
        return;
    }

    list.innerHTML = '';
    data.articles.forEach((article, index) => {
        const item = document.createElement('article');
        item.className = `article-card${article.is_read ? '' : ' unread'}`;
        if (state.currentArticle?.id === article.id) item.classList.add('active');
        if (index === state.selectedArticleIndex) item.classList.add('selected');
        item.dataset.articleIndex = index;

        item.innerHTML = `
            <div class="article-card-main">
                <h3>${escapeHtml(article.title)}</h3>
                <p>${escapeHtml(article.summary) || TEXT.noSummary}</p>
            </div>
            <div class="article-card-meta">
                <span class="feed-tag">${escapeHtml(article.feed_title)}</span>
                ${formatDate(article.published_at) ? `<span>${formatDate(article.published_at)}</span>` : ''}
                ${article.is_starred ? '<span class="star-icon">*</span>' : ''}
            </div>
        `;
        item.addEventListener('click', () => openArticle(article));
        list.appendChild(item);
    });
}

function updateSelectedArticle() {
    $$('.article-card').forEach((card) => {
        const index = Number(card.dataset.articleIndex);
        card.classList.toggle('selected', index === state.selectedArticleIndex);
        if (index === state.selectedArticleIndex) {
            card.scrollIntoView({ block: 'nearest' });
        }
    });
}

function moveArticleSelection(delta) {
    if (!state.articles.length || !$('#reader').classList.contains('hidden')) return;
    state.selectedArticleIndex = Math.min(
        state.articles.length - 1,
        Math.max(0, state.selectedArticleIndex + delta)
    );
    updateSelectedArticle();
}

function getSelectedArticle() {
    if (state.selectedArticleIndex < 0) return null;
    return state.articles[state.selectedArticleIndex] || null;
}

function renderPagination(data) {
    const pagination = $('#pagination');
    if (data.total_pages <= 1) {
        pagination.innerHTML = '';
        return;
    }

    pagination.innerHTML = `
        <button ${state.page <= 1 ? 'disabled' : ''} id="prev-page">${TEXT.previousPage}</button>
        <span class="page-info">${state.page} / ${data.total_pages}</span>
        <button ${state.page >= data.total_pages ? 'disabled' : ''} id="next-page">${TEXT.nextPage}</button>
    `;

    $('#prev-page')?.addEventListener('click', () => {
        state.page -= 1;
        loadArticles();
    });
    $('#next-page')?.addEventListener('click', () => {
        state.page += 1;
        loadArticles();
    });
}

async function openArticle(article) {
    state.currentArticle = article;
    $('#app').classList.add('reader-open');
    $('#reader').classList.remove('hidden');
    $('#reader-content').innerHTML = '<div class="loading"><div class="spinner"></div></div>';

    try {
        const full = await API.get(`/api/articles/${article.id}`);
        renderArticle(full);

        if (!article.is_read) {
            await API.put(`/api/articles/${article.id}/read`, { is_read: true });
            article.is_read = true;
            loadStats();
            loadFeeds();
            loadArticles();
        } else {
            loadArticles();
        }
    } catch (e) {
        $('#reader-content').innerHTML = `<div class="empty-state"><p>${TEXT.loadingFailed}</p></div>`;
    }
}

function renderArticle(article) {
    const date = article.published_at
        ? new Date(article.published_at).toLocaleString('zh-CN')
        : '';
    const articleContent = article.content || escapeHtml(article.summary) || `<p>${TEXT.noContent}</p>`;
    const isExcerptOnly = !article.content || article.content.trim() === (article.summary || '').trim();
    const originalLink = article.url
        ? `<a class="reader-original-link" href="${escapeHtml(article.url)}" target="_blank" rel="noopener noreferrer">${TEXT.readOriginal}</a>`
        : '';
    const excerptNotice = isExcerptOnly ? `
        <div class="reader-notice">
            <strong>${TEXT.excerptOnlyTitle}</strong>
            <p>${TEXT.excerptOnlyBody}</p>
            ${originalLink}
        </div>
    ` : '';

    $('#reader-content').innerHTML = `
        <article class="reader-article">
            <header>
                <h1>${escapeHtml(article.title)}</h1>
                <div class="reader-meta">
                    <span>${escapeHtml(article.feed_title)}</span>
                    ${article.author ? `<span>${escapeHtml(article.author)}</span>` : ''}
                    ${date ? `<span>${date}</span>` : ''}
                </div>
            </header>
            ${excerptNotice}
            <div class="reader-body">${articleContent}</div>
        </article>
    `;

    const starBtn = $('#star-btn');
    starBtn.textContent = article.is_starred ? '*' : '+';
    starBtn.classList.toggle('starred', article.is_starred);
    $('#open-original-btn').href = article.url;
    state.currentArticle = article;
}

async function toggleArticleStar(article) {
    if (!article) return;
    try {
        const updated = await API.put(`/api/articles/${article.id}/star`, { is_starred: !article.is_starred });
        if (state.currentArticle?.id === updated.id) {
            state.currentArticle = updated;
            $('#star-btn').textContent = updated.is_starred ? '*' : '+';
            $('#star-btn').classList.toggle('starred', updated.is_starred);
        }
        await Promise.all([loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.markDoneFailed, 'error');
    }
}

async function toggleArticleRead(article) {
    if (!article) return;
    try {
        await API.put(`/api/articles/${article.id}/read`, { is_read: !article.is_read });
        await Promise.all([loadStats(), loadFeeds(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.markDoneFailed, 'error');
    }
}

function closeModal(modalId) {
    $(modalId).classList.add('hidden');
}

$$('.stat-item').forEach((item) => {
    item.addEventListener('click', () => {
        state.filter = item.dataset.filter;
        state.feedId = null;
        state.feedTitle = '';
        state.page = 1;
        updateFilterUI();
        loadFeeds();
        loadArticles();
    });
});

$('#close-reader-btn').addEventListener('click', () => {
    $('#app').classList.remove('reader-open');
    $('#reader').classList.add('hidden');
    state.currentArticle = null;
    loadArticles();
});

$('#star-btn').addEventListener('click', async () => {
    await toggleArticleStar(state.currentArticle);
});

let searchTimer;
$('#search-input').addEventListener('input', (e) => {
    const value = e.target.value.trim();
    $('#search-clear-btn').style.display = value ? 'inline-flex' : 'none';

    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => {
        state.searchQuery = value;
        state.page = 1;
        loadArticles();
    }, 300);
});

$('#search-clear-btn').addEventListener('click', () => {
    $('#search-input').value = '';
    $('#search-clear-btn').style.display = 'none';
    state.searchQuery = '';
    state.page = 1;
    loadArticles();
});

$('#mark-all-read-btn').addEventListener('click', async () => {
    const body = {};
    if (state.feedId) body.feed_id = state.feedId;
    try {
        const res = await API.put('/api/articles/mark-all-read', body);
        showToast(res.message, 'success');
        await Promise.all([loadStats(), loadFeeds(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.markDoneFailed, 'error');
    }
});

$('#add-feed-btn').addEventListener('click', () => {
    $('#feed-url-input').value = '';
    $('#feed-category-input').value = '';
    $('#add-feed-modal').classList.remove('hidden');
    $('#feed-url-input').focus();
});

$('#cancel-add-feed').addEventListener('click', () => closeModal('#add-feed-modal'));

$('#confirm-add-feed').addEventListener('click', async () => {
    const url = $('#feed-url-input').value.trim();
    const category = $('#feed-category-input').value.trim() || TEXT.defaultCategory;
    if (!url) {
        showToast(TEXT.urlRequired, 'error');
        return;
    }

    const btn = $('#confirm-add-feed');
    btn.textContent = TEXT.addBusy;
    btn.disabled = true;

    try {
        const res = await API.post('/api/feeds', { url, category });
        showToast(res.message || TEXT.addDone, 'success');
        closeModal('#add-feed-modal');
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.addFailed, 'error');
    } finally {
        btn.textContent = TEXT.add;
        btn.disabled = false;
    }
});

$('#cancel-edit-feed').addEventListener('click', () => {
    closeModal('#edit-feed-modal');
    state.editingFeed = null;
});

$('#confirm-edit-feed').addEventListener('click', async () => {
    if (!state.editingFeed) return;

    const title = $('#edit-feed-title-input').value.trim();
    const category = $('#edit-feed-category-input').value.trim() || TEXT.defaultCategory;
    const description = $('#edit-feed-description-input').value.trim();
    if (!title) {
        showToast(TEXT.titleRequired, 'error');
        return;
    }

    const btn = $('#confirm-edit-feed');
    btn.textContent = TEXT.saveBusy;
    btn.disabled = true;

    try {
        const updated = await API.put(`/api/feeds/${state.editingFeed.id}`, { title, category, description });
        if (state.feedId === updated.id) state.feedTitle = updated.title;
        showToast(TEXT.saveDone, 'success');
        closeModal('#edit-feed-modal');
        state.editingFeed = null;
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.saveFailed, 'error');
    } finally {
        btn.textContent = TEXT.save;
        btn.disabled = false;
    }
});

$('#refresh-all-btn').addEventListener('click', async () => {
    const btn = $('#refresh-all-btn');
    btn.textContent = `${TEXT.refreshAll}...`;
    btn.disabled = true;

    try {
        const res = await API.post('/api/feeds/refresh-all');
        showToast(res.message || TEXT.refreshDone, 'success');
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.refreshFailed, 'error');
    } finally {
        btn.textContent = TEXT.refreshAll;
        btn.disabled = false;
    }
});

$('#settings-btn').addEventListener('click', () => {
    $('#settings-modal').classList.remove('hidden');
});

$('#close-settings-btn').addEventListener('click', () => {
    closeModal('#settings-modal');
});

$('#cleanup-read-btn').addEventListener('click', async () => {
    const btn = $('#cleanup-read-btn');
    btn.textContent = TEXT.cleanupBusy;
    btn.disabled = true;

    try {
        const res = await API.post('/api/articles/cleanup-read', { days: 30 });
        showToast(`${TEXT.cleanupDone}: ${res.deleted || 0}`, 'success');
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.cleanupFailed, 'error');
    } finally {
        btn.textContent = TEXT.cleanup;
        btn.disabled = false;
    }
});

$('#import-opml-btn').addEventListener('click', () => {
    closeModal('#settings-modal');
    $('#opml-file-input').value = '';
    $('#import-modal').classList.remove('hidden');
});

$('#cancel-import').addEventListener('click', () => closeModal('#import-modal'));

$('#confirm-import').addEventListener('click', async () => {
    const file = $('#opml-file-input').files[0];
    if (!file) {
        showToast(TEXT.fileRequired, 'error');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    const btn = $('#confirm-import');
    btn.textContent = TEXT.importBusy;
    btn.disabled = true;

    try {
        const response = await fetch('/api/opml/import', {
            method: 'POST',
            body: formData,
        });
        const res = await response.json();
        if (!response.ok || res.error) throw new Error(res.error || TEXT.importFailed);
        showToast(res.message, 'success');
        closeModal('#import-modal');
        await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
    } catch (e) {
        showToast(e.message || TEXT.importFailed, 'error');
    } finally {
        btn.textContent = TEXT.import;
        btn.disabled = false;
    }
});

$('#export-opml-btn').addEventListener('click', () => {
    window.location.href = '/api/opml/export';
});

$$('.modal-overlay').forEach((overlay) => {
    overlay.addEventListener('click', () => {
        overlay.parentElement.classList.add('hidden');
        state.editingFeed = null;
    });
});

function isTypingTarget(target) {
    const tag = target.tagName;
    return tag === 'INPUT' || tag === 'TEXTAREA' || target.isContentEditable;
}

function hasOpenModal() {
    return Array.from($$('.modal')).some((modal) => !modal.classList.contains('hidden'));
}

document.addEventListener('keydown', async (event) => {
    if (isTypingTarget(event.target) || hasOpenModal()) return;

    const key = event.key.toLowerCase();
    if (key === 'j') {
        event.preventDefault();
        moveArticleSelection(1);
    } else if (key === 'k') {
        event.preventDefault();
        moveArticleSelection(-1);
    } else if (event.key === 'Enter') {
        const article = getSelectedArticle();
        if (article && $('#reader').classList.contains('hidden')) {
            event.preventDefault();
            openArticle(article);
        }
    } else if (event.key === 'Escape') {
        if (!$('#reader').classList.contains('hidden')) {
            event.preventDefault();
            $('#close-reader-btn').click();
        }
    } else if (key === 's') {
        event.preventDefault();
        await toggleArticleStar(state.currentArticle || getSelectedArticle());
    } else if (key === 'm') {
        event.preventDefault();
        await toggleArticleRead(state.currentArticle || getSelectedArticle());
    }
});

(async function init() {
    updateFilterUI();
    await Promise.all([loadFeeds(), loadStats(), loadArticles()]);
})();
