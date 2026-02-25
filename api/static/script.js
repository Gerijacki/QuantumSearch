// ── Helpers ──────────────────────────────────────────
function setLoading(btnEl, loading) {
    const text = btnEl.querySelector('.btn-text');
    const loader = btnEl.querySelector('.btn-loader');
    if (loading) {
        text.classList.add('hidden');
        loader.classList.remove('hidden');
        btnEl.disabled = true;
    } else {
        text.classList.remove('hidden');
        loader.classList.add('hidden');
        btnEl.disabled = false;
    }
}

function showToast(id, message, type = 'success') {
    const el = document.getElementById(id);
    el.textContent = message;
    el.className = `toast ${type}`;
    el.classList.remove('hidden');
    setTimeout(() => el.classList.add('hidden'), 4000);
}

// ── Search ────────────────────────────────────────────
async function handleSearch() {
    const query = document.getElementById('searchInput').value.trim();
    if (!query) return;

    const btn = document.getElementById('searchBtn');
    const resultsDiv = document.getElementById('results');
    setLoading(btn, true);
    resultsDiv.innerHTML = '';

    try {
        const response = await fetch(`/search?q=${encodeURIComponent(query)}`);
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();

        if (!data.results || data.results.length === 0) {
            resultsDiv.innerHTML = `
                <div class="empty-state">
                    <p style="font-size:2rem;margin-bottom:.5rem">🔍</p>
                    <p>No se encontraron resultados para <strong>"${escapeHtml(query)}"</strong></p>
                    <p style="margin-top:.5rem;font-size:.85rem">Prueba indexar algunas URLs primero.</p>
                </div>`;
        } else {
            resultsDiv.innerHTML = `<p class="results-header">${data.results.length} resultado(s) para "<strong>${escapeHtml(query)}</strong>"</p>`;
            data.results.forEach((res, i) => {
                const card = document.createElement('div');
                card.className = 'result-card';
                card.style.animationDelay = `${i * 0.05}s`;
                card.innerHTML = `
                    <div class="result-meta">
                        <span class="result-title">${escapeHtml(res.title || 'Sin título')}</span>
                        <span class="result-score">score: ${res.score.toFixed(4)}</span>
                    </div>
                    <a href="${escapeHtml(res.url)}" class="result-url" target="_blank" rel="noopener">${escapeHtml(res.url)}</a>
                `;
                resultsDiv.appendChild(card);
            });
        }
    } catch (err) {
        resultsDiv.innerHTML = `<div class="empty-state" style="color:#fca5a5">⚠️ Error al conectar con el motor de búsqueda.<br><small>${err.message}</small></div>`;
    } finally {
        setLoading(btn, false);
    }
}

// ── Crawl ─────────────────────────────────────────────
async function handleCrawl() {
    const url = document.getElementById('crawlInput').value.trim();
    if (!url) return;

    const btn = document.getElementById('crawlBtn');
    setLoading(btn, true);

    try {
        const response = await fetch('/crawl', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url })
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        showToast('crawlMsg', `✓ URL enviada para indexación: ${url}`, 'success');
        document.getElementById('crawlInput').value = '';
    } catch (err) {
        showToast('crawlMsg', `✗ Error al enviar la URL: ${err.message}`, 'error');
    } finally {
        setLoading(btn, false);
    }
}

// ── Status polling ────────────────────────────────────
async function updateStatus() {
    const pill = document.getElementById('statusPill');
    const count = document.getElementById('queueCount');
    try {
        const response = await fetch('/status');
        const data = await response.json();
        pill.className = 'pill-link status-online';
        pill.querySelector('.status-dot').style.display = 'inline-block';
        count.textContent = data.queue_length;
    } catch {
        pill.className = 'pill-link status-offline';
        pill.querySelector('.status-dot').style.display = 'none';
        count.textContent = 'offline';
    }
}

// ── Keyboard shortcuts ────────────────────────────────
document.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
        const active = document.activeElement;
        if (active.id === 'searchInput') handleSearch();
        if (active.id === 'crawlInput') handleCrawl();
    }
});

// ── Helpers ───────────────────────────────────────────
function escapeHtml(s) {
    return String(s)
        .replace(/&/g,'&amp;').replace(/</g,'&lt;')
        .replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}

// ── Init ──────────────────────────────────────────────
updateStatus();
setInterval(updateStatus, 5000);
