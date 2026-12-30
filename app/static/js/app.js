// MoneyManager Pro - Main JavaScript

// ============ CSRF TOKEN FOR AJAX ============
(function() {
    const csrfMeta = document.querySelector('meta[name="csrf-token"]');
    if (csrfMeta) {
        const csrfToken = csrfMeta.getAttribute('content');
        const origFetch = window.fetch;
        window.fetch = function(url, options) {
            options = options || {};
            if (options.method && ['POST', 'PUT', 'DELETE', 'PATCH'].includes(options.method.toUpperCase())) {
                options.headers = options.headers || {};
                // For FormData, set as header; for JSON, set as header
                if (options.body instanceof FormData) {
                    options.body.append('csrf_token', csrfToken);
                } else {
                    if (typeof options.headers === 'object' && !(options.headers instanceof Headers)) {
                        options.headers['X-CSRFToken'] = csrfToken;
                    }
                }
            }
            return origFetch.call(this, url, options);
        };
    }
})();

// Chart.js color palette
const chartColors = [
    '#6C5CE7', '#00CEC9', '#FD79A8', '#FDCB6E', '#E17055',
    '#0984E3', '#00B894', '#D63031', '#6C5CE7', '#A29BFE',
    '#55EFC4', '#81ECEC', '#74B9FF', '#DFE6E9', '#B2BEC3'
];

// Sidebar toggle for mobile
function toggleSidebar() {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    sidebar.classList.toggle('show');
    if (overlay) overlay.classList.toggle('show');
    // Prevent body scroll when sidebar is open
    document.body.style.overflow = sidebar.classList.contains('show') ? 'hidden' : '';
}

// Sidebar expand/collapse for desktop (button click)
function toggleSidebarExpand() {
    const sidebar = document.getElementById('sidebar');
    const isExpanded = sidebar.classList.toggle('expanded');
    localStorage.setItem('sidebar_expanded', isExpanded ? '1' : '0');
    // Update main-content margin
    const main = document.querySelector('.main-content');
    if (main) {
        main.style.marginLeft = isExpanded ? 'var(--sidebar-width)' : 'var(--sidebar-collapsed-width)';
    }
    // Update icon
    const icon = document.getElementById('sidebarExpandIcon');
    if (icon) icon.textContent = isExpanded ? 'menu_open' : 'menu';
    // Update tooltips
    updateSidebarTooltips();
}

// Set/remove tooltips on sidebar links based on collapsed/expanded state
function updateSidebarTooltips() {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;
    // Skip tooltips entirely on touch/mobile devices
    if ('ontouchstart' in window || navigator.maxTouchPoints > 0 || window.innerWidth < 992) return;
    const isExpanded = sidebar.classList.contains('expanded');
    sidebar.querySelectorAll('.sidebar-nav .nav-link, .sidebar-footer .nav-link').forEach(function(link) {
        // Clean up old listeners
        if (link._tipEnter) {
            link.removeEventListener('mouseenter', link._tipEnter);
            link.removeEventListener('mouseleave', link._tipLeave);
            link._tipEnter = null;
            link._tipLeave = null;
        }
        if (link._tipEl) { link._tipEl.remove(); link._tipEl = null; }
        link.removeAttribute('data-tip');
        link.removeAttribute('title');

        if (isExpanded) return;

        var spans = link.querySelectorAll('span');
        if (spans.length < 2) return;
        var text = spans[1].textContent.trim();
        if (!text) return;

        link._tipEnter = function() {
            var tip = document.createElement('div');
            tip.className = 'sidebar-tooltip';
            tip.textContent = text;
            document.body.appendChild(tip);
            var rect = link.getBoundingClientRect();
            tip.style.top = (rect.top + rect.height / 2) + 'px';
            tip.style.left = (rect.right + 10) + 'px';
            link._tipEl = tip;
            // Fade in
            requestAnimationFrame(function() { tip.classList.add('show'); });
        };
        link._tipLeave = function() {
            if (link._tipEl) { link._tipEl.remove(); link._tipEl = null; }
        };
        link.addEventListener('mouseenter', link._tipEnter);
        link.addEventListener('mouseleave', link._tipLeave);
    });
}

// Restore sidebar state from localStorage
(function() {
    const saved = localStorage.getItem('sidebar_expanded');
    if (saved === '1') {
        const sidebar = document.getElementById('sidebar');
        if (sidebar) sidebar.classList.add('expanded');
        const main = document.querySelector('.main-content');
        if (main) main.style.marginLeft = 'var(--sidebar-width)';
        const icon = document.getElementById('sidebarExpandIcon');
        if (icon) icon.textContent = 'menu_open';
    }
    // Set initial tooltips after DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', updateSidebarTooltips);
    } else {
        updateSidebarTooltips();
    }
})();

// Close sidebar on outside click (mobile)
document.addEventListener('click', function(e) {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const toggle = document.querySelector('.sidebar-toggle');
    if (sidebar && window.innerWidth < 992) {
        if (!sidebar.contains(e.target) && toggle && !toggle.contains(e.target) && !e.target.closest('.sidebar-overlay')) {
            sidebar.classList.remove('show');
            if (overlay) overlay.classList.remove('show');
            document.body.style.overflow = '';
        }
    }
});

// Theme toggle (light/dark)
function toggleTheme() {
    const html = document.documentElement;
    const currentTheme = html.getAttribute('data-bs-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-bs-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    
    const icon = document.getElementById('themeIcon');
    if (icon) {
        icon.textContent = newTheme === 'dark' ? 'light_mode' : 'dark_mode';
    }
}

// Load saved theme
(function() {
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        document.documentElement.setAttribute('data-bs-theme', savedTheme);
        const icon = document.getElementById('themeIcon');
        if (icon) {
            icon.textContent = savedTheme === 'dark' ? 'light_mode' : 'dark_mode';
        }
    }
})();

// Format Indian currency
function formatINR(amount) {
    return '₹' + Number(amount).toLocaleString('en-IN', { maximumFractionDigits: 0 });
}

// Auto-dismiss alerts after 5 seconds
document.querySelectorAll('.alert-dismissible').forEach(function(alert) {
    setTimeout(function() {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
        bsAlert.close();
    }, 5000);
});

// ============ TABLE SEARCH & FILTER ============

// Full-text search across all visible columns
function filterTable(tableId, query) {
    const table = document.getElementById(tableId);
    if (!table) return;
    const rows = table.querySelectorAll('tbody tr');
    const q = query.toLowerCase().trim();
    rows.forEach(row => {
        if (row.cells.length <= 1) return; // skip "no records" rows
        const text = row.textContent.toLowerCase();
        row.style.display = q === '' || text.includes(q) ? '' : 'none';
    });
}

// Filter by specific column value (badge text or cell text)
function filterTableByCol(tableId, colIndex, value) {
    const table = document.getElementById(tableId);
    if (!table) return;
    const rows = table.querySelectorAll('tbody tr');
    rows.forEach(row => {
        if (row.cells.length <= 1) return;
        const cell = row.cells[colIndex];
        if (!cell) return;
        const cellText = cell.textContent.trim();
        row.style.display = value === '' || cellText === value ? '' : 'none';
    });
    // Also clear the text search when filter changes
    const searchInput = table.closest('.card').querySelector('input[type="text"]');
    if (searchInput) searchInput.value = '';
}

// ============ SIDEBAR GROUPS (collapsible categories) ============
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('.sidebar-group-toggle').forEach(function(btn) {
        btn.addEventListener('click', function() {
            const sidebar = document.getElementById('sidebar');
            // Desktop icon-only sidebar: expand it first so the group labels are readable
            if (sidebar && !sidebar.classList.contains('expanded') && window.innerWidth >= 992) {
                toggleSidebarExpand();
            }
            const items = document.querySelector('.sidebar-group-items[data-group="' + btn.dataset.group + '"]');
            if (!items) return;
            const open = items.classList.toggle('collapsed') === false;
            btn.setAttribute('aria-expanded', open);
            try {
                const saved = JSON.parse(localStorage.getItem('sidebar_groups') || '{}');
                saved[btn.dataset.group] = open;
                localStorage.setItem('sidebar_groups', JSON.stringify(saved));
            } catch (e) {}
        });
    });
});

// ============ SIDEBAR SEARCH / FILTER ============
(function() {
    document.addEventListener('DOMContentLoaded', function() {
        const input = document.getElementById('sidebarSearchInput');
        const clearBtn = document.getElementById('sidebarSearchClear');
        const noResult = document.getElementById('sidebarNoResult');
        if (!input) return;

        const nav = document.querySelector('.sidebar-nav');
        const links = nav.querySelectorAll('.nav-link');

        // Clicking search icon in collapsed sidebar expands it
        const searchIcon = document.querySelector('.sidebar-search-icon');
        if (searchIcon) {
            searchIcon.addEventListener('click', function() {
                const sidebar = document.getElementById('sidebar');
                if (sidebar && !sidebar.classList.contains('expanded') && window.innerWidth >= 992) {
                    toggleSidebarExpand();
                    setTimeout(function() { input.focus(); }, 350);
                }
            });
        }

        input.addEventListener('input', function() {
            const q = this.value.toLowerCase().trim();
            clearBtn.style.display = q ? '' : 'none';

            let visibleCount = 0;
            links.forEach(function(link) {
                const text = link.textContent.toLowerCase();
                const match = !q || text.includes(q);
                link.classList.toggle('search-hidden', !match);
                if (match) visibleCount++;
            });

            // While searching, open every group and hide groups with no matching links
            nav.classList.toggle('searching', !!q);
            nav.querySelectorAll('.sidebar-group-items').forEach(function(items) {
                const hasVisible = !!items.querySelector('.nav-link:not(.search-hidden)');
                items.classList.toggle('search-hidden', !hasVisible);
                const toggle = nav.querySelector('.sidebar-group-toggle[data-group="' + items.dataset.group + '"]');
                if (toggle) toggle.classList.toggle('search-hidden', !hasVisible);
            });

            noResult.style.display = (q && visibleCount === 0) ? '' : 'none';
        });

        clearBtn.addEventListener('click', function() {
            input.value = '';
            input.dispatchEvent(new Event('input'));
            input.focus();
        });

        // Keyboard shortcut: Ctrl+K or / to focus search (when sidebar is visible)
        document.addEventListener('keydown', function(e) {
            if ((e.ctrlKey && e.key === 'k') || (e.key === '/' && !['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName))) {
                e.preventDefault();
                const sidebar = document.getElementById('sidebar');
                if (sidebar && !sidebar.classList.contains('expanded') && window.innerWidth >= 992) {
                    toggleSidebarExpand();
                }
                setTimeout(function() { input.focus(); }, 350);
            }
        });
    });
})();
