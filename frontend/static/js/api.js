/**
 * TaskFlow — Shared API Client & Utilities
 * All pages import this via <script src="/static/js/api.js">
 */

const API_BASE = '/api/v1';
const TOKEN_KEY = 'tms_token';
const USER_KEY  = 'tms_user';

// ── Token helpers ─────────────────────────────────────────────────────────────
const Auth = {
  getToken()  { return localStorage.getItem(TOKEN_KEY); },
  getUser()   { try { return JSON.parse(localStorage.getItem(USER_KEY)); } catch { return null; } },
  isLoggedIn(){ return !!this.getToken(); },
  isAdmin()   { return this.getUser()?.role === 'admin'; },
  save(token, user) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  },
  requireAuth() {
    if (!this.isLoggedIn()) { window.location.href = '/pages/login.html'; return false; }
    return true;
  },
  requireGuest() {
    if (this.isLoggedIn()) { window.location.href = '/pages/dashboard.html'; return false; }
    return true;
  }
};

// ── HTTP client ───────────────────────────────────────────────────────────────
async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  const token = Auth.getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));

  if (res.status === 401) {
    Auth.clear();
    window.location.href = '/pages/login.html';
    return;
  }

  return { ok: res.ok, status: res.status, data };
}

const API = {
  post: (path, body)   => apiFetch(path, { method: 'POST', body: JSON.stringify(body) }),
  get:  (path)         => apiFetch(path, { method: 'GET' }),
  put:  (path, body)   => apiFetch(path, { method: 'PUT',  body: JSON.stringify(body) }),
  del:  (path)         => apiFetch(path, { method: 'DELETE' }),
};

// ── UI helpers ────────────────────────────────────────────────────────────────
function showAlert(containerId, message, type = 'error') {
  const el = document.getElementById(containerId);
  if (!el) return;
  const icons = { success: '✓', error: '✕', info: 'ℹ' };
  el.innerHTML = `<div class="alert alert-${type} fade-in">
    <span>${icons[type] || '!'}</span> ${escapeHtml(message)}
  </div>`;
}

function clearAlert(containerId) {
  const el = document.getElementById(containerId);
  if (el) el.innerHTML = '';
}

function setLoading(btn, loading, label = '') {
  if (loading) {
    btn.disabled = true;
    btn.dataset.original = btn.innerHTML;
    btn.innerHTML = `<span class="spinner"></span> Loading…`;
  } else {
    btn.disabled = false;
    btn.innerHTML = btn.dataset.original || label;
  }
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;')
    .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function formatDate(iso) {
  if (!iso) return '—';
  return new Date(iso).toLocaleDateString('en-US', {
    year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
  });
}

function statusBadge(status) {
  const map = {
    'Pending':     'badge-pending',
    'In Progress': 'badge-in-progress',
    'Completed':   'badge-completed',
  };
  return `<span class="badge ${map[status] || ''}">${escapeHtml(status)}</span>`;
}

function roleBadge(role) {
  return `<span class="badge badge-${role}">${escapeHtml(role)}</span>`;
}

// ── Nav renderer ─────────────────────────────────────────────────────────────
function renderNav(activePage = '') {
  const user = Auth.getUser();
  if (!user) return;

  const navEl = document.getElementById('nav');
  if (!navEl) return;

  const adminLinks = Auth.isAdmin()
    ? `<a href="/pages/admin.html" class="nav-link ${activePage==='admin'?'active':''}">Admin</a>`
    : '';

  navEl.innerHTML = `
    <a class="nav-brand" href="/pages/dashboard.html">Task<span>Flow</span></a>
    <div class="nav-links">
      <a href="/pages/dashboard.html" class="nav-link ${activePage==='dashboard'?'active':''}">Dashboard</a>
      <a href="/pages/tasks.html"     class="nav-link ${activePage==='tasks'?'active':''}">Tasks</a>
      ${adminLinks}
    </div>
    <div class="nav-user">
      <span>${escapeHtml(user.username)}</span>
      ${roleBadge(user.role)}
      <button class="btn btn-ghost btn-sm" onclick="handleLogout()">Logout</button>
    </div>
  `;
}

function handleLogout() {
  Auth.clear();
  window.location.href = '/pages/login.html';
}
