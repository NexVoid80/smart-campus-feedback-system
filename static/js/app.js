/**
 * Campus Service Feedback System (PS-18)
 * Core Application Controller & UI State Utilities
 */

// Global State
const appState = {
    currentView: 'student-view',
    services: [],
    categories: [],
    selectedServiceForFeedback: null,
    adminFilters: {
        timeframe: '30',
        service_id: '',
        rating: '',
        status: '',
        sentiment: '',
        is_urgent: '',
        search: ''
    }
};

/**
 * Switch view panels (Student Feedback, Track Feedback, Admin Dashboard)
 */
function switchView(viewId) {
    appState.currentView = viewId;

    // Update view panels
    document.querySelectorAll('.view-panel').forEach(panel => {
        panel.classList.remove('active');
    });
    const targetPanel = document.getElementById(viewId);
    if (targetPanel) {
        targetPanel.classList.add('active');
    }

    // Update navigation tab highlights
    document.querySelectorAll('.nav-tab').forEach(tab => {
        tab.classList.remove('active');
        tab.setAttribute('aria-selected', 'false');
    });

    if (viewId === 'student-view') {
        document.getElementById('tab-student')?.classList.add('active');
        document.getElementById('tab-student')?.setAttribute('aria-selected', 'true');
        loadServices();
    } else if (viewId === 'track-view') {
        document.getElementById('tab-track')?.classList.add('active');
        document.getElementById('tab-track')?.setAttribute('aria-selected', 'true');
    } else if (viewId === 'admin-view') {
        document.getElementById('tab-admin')?.classList.add('active');
        document.getElementById('tab-admin')?.setAttribute('aria-selected', 'true');
        loadAdminData();
    }

    window.scrollTo({ top: 0, behavior: 'smooth' });
}

/**
 * Toast Notification System
 */
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    
    let iconClass = 'fa-circle-info';
    if (type === 'success') iconClass = 'fa-circle-check';
    if (type === 'error') iconClass = 'fa-triangle-exclamation';

    toast.innerHTML = `<i class="fa-solid ${iconClass}"></i> <span>${escapeHtml(message)}</span>`;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(10px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/**
 * Escape HTML to prevent XSS injection
 */
function escapeHtml(text) {
    if (!text) return '';
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return String(text).replace(/[&<>"']/g, m => map[m]);
}

/**
 * Debounce helper for instant search inputs
 */
function debounce(func, delay = 300) {
    let timer;
    return function (...args) {
        clearTimeout(timer);
        timer = setTimeout(() => func.apply(this, args), delay);
    };
}

/**
 * Format star representation string
 */
function renderStars(rating) {
    const rounded = Math.round(Number(rating) || 0);
    let html = '';
    for (let i = 1; i <= 5; i++) {
        if (i <= rounded) {
            html += '<i class="fa-solid fa-star"></i>';
        } else {
            html += '<i class="fa-regular fa-star" style="color:#cbd5e1"></i>';
        }
    }
    return html;
}

/**
 * Copy Tracking Code to Clipboard
 */
function copyTrackingCode() {
    const code = document.getElementById('success-tracking-code')?.innerText;
    if (code) {
        navigator.clipboard.writeText(code).then(() => {
            showToast('Tracking code copied to clipboard!', 'success');
        }).catch(() => {
            showToast('Code: ' + code, 'info');
        });
    }
}

// Initialize on DOM Ready
document.addEventListener('DOMContentLoaded', () => {
    loadServices();
    // Preload admin urgent count for navigation badge
    fetch('/api/analytics/summary?days=30')
        .then(r => r.json())
        .then(res => {
            if (res.success && res.data.urgent_count > 0) {
                const badge = document.getElementById('urgent-badge-pill');
                if (badge) {
                    badge.innerText = res.data.urgent_count;
                    badge.classList.remove('hidden');
                }
            }
        })
        .catch(err => console.error('Error fetching badge metrics:', err));
});
