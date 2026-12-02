// ==========================================================================
// JIVAHAR UNIVERSAL SIDEBAR & DRAWER CONTROLLER (Desktop & Mobile)
// ==========================================================================

(function() {
    'use strict';

    function isMobile() {
        return window.innerWidth <= 1024;
    }

    function ensureBackdrop() {
        let backdrop = document.querySelector('.sidebar-backdrop');
        if (!backdrop) {
            backdrop = document.createElement('div');
            backdrop.className = 'sidebar-backdrop';
            backdrop.addEventListener('click', window.closeSidebar);
            backdrop.addEventListener('touchstart', window.closeSidebar, { passive: true });
            document.body.appendChild(backdrop);
        }
        return backdrop;
    }

    function ensureCloseButton() {
        const header = document.querySelector('.sidebar .sidebar-header, aside.sidebar .sidebar-header');
        if (header && !header.querySelector('.sidebar-close-btn')) {
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'sidebar-close-btn';
            btn.setAttribute('aria-label', 'Close Navigation Menu');
            btn.setAttribute('title', 'Close Menu');
            btn.innerHTML = '<i class="fa-solid fa-xmark"></i>';
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                window.closeSidebar();
            });
            header.appendChild(btn);
        }
    }

    window.toggleSidebar = function(e) {
        if (e) {
            if (e.preventDefault) e.preventDefault();
            if (e.stopPropagation) e.stopPropagation();
        }
        const sidebar = document.querySelector('.sidebar, aside.sidebar');
        if (!sidebar) return;

        if (isMobile()) {
            const backdrop = ensureBackdrop();
            const isOpen = sidebar.classList.contains('mobile-open') || document.body.classList.contains('sidebar-open');
            if (isOpen) {
                window.closeSidebar();
            } else {
                sidebar.classList.add('mobile-open');
                document.body.classList.add('sidebar-open');
                backdrop.classList.add('active');
            }
        } else {
            // Desktop toggle: collapse / expand
            document.body.classList.toggle('sidebar-desktop-collapsed');
            sidebar.classList.toggle('desktop-collapsed');
        }
    };

    // Alias for backward compatibility
    window.toggleMobileSidebar = window.toggleSidebar;

    window.closeSidebar = function(e) {
        if (e && e.stopPropagation) e.stopPropagation();
        const sidebar = document.querySelector('.sidebar, aside.sidebar');
        if (sidebar) {
            sidebar.classList.remove('mobile-open');
        }
        document.body.classList.remove('sidebar-open');
        const backdrop = document.querySelector('.sidebar-backdrop');
        if (backdrop) {
            backdrop.classList.remove('active');
        }
    };

    window.closeMobileSidebar = window.closeSidebar;

    function attachSidebarHandlers() {
        ensureBackdrop();
        ensureCloseButton();

        // 1. Attach to all hamburger buttons
        const hamburgerBtns = document.querySelectorAll('.hamburger-btn, [data-toggle="sidebar"]');
        hamburgerBtns.forEach(btn => {
            btn.onclick = window.toggleSidebar;
            btn.style.cursor = 'pointer';
        });

        // 2. Attach to sidebar menu links so clicking a tab on mobile auto-closes drawer
        const sidebar = document.querySelector('.sidebar, aside.sidebar');
        if (sidebar) {
            sidebar.querySelectorAll('a, .menu-item, .sidebar-tab-btn, button:not(.sidebar-close-btn)').forEach(el => {
                el.addEventListener('click', () => {
                    if (isMobile()) {
                        window.closeSidebar();
                    }
                });
            });
        }

        // 3. Escape key to close
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                window.closeSidebar();
            }
        });

        // 4. Auto-close if resizing up to large desktop
        window.addEventListener('resize', () => {
            if (!isMobile()) {
                window.closeMobileSidebar();
            }
        });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', attachSidebarHandlers);
    } else {
        attachSidebarHandlers();
    }
})();
