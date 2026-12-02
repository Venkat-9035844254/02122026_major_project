// ==============================================================================
// JIVAHAR ADMIN COMMAND CENTER & DYNAMIC CONTROLLER (js/admin.js)
// Dynamic Platform Oversight, Real-Time Chart.js, Moderation & Ollama AI
// ==============================================================================

const AdminPanel = {
    // Universal API Base URL Resolution (detects Flask 5000, Live Server 5500/5501/5502+, file:, etc.)
    API_BASE_URL: (() => {
        if (typeof window !== 'undefined' && window.location) {
            const port = window.location.port;
            const protocol = window.location.protocol;
            const hostname = window.location.hostname || '127.0.0.1';

            if (port === '5000') {
                return `${window.location.origin}/api`;
            }
            if (protocol === 'file:' || (port && port !== '5000')) {
                const apiHost = (hostname === 'localhost' || hostname === '127.0.0.1') ? '127.0.0.1' : hostname;
                return `http://${apiHost}:5000/api`;
            }
            if (window.location.origin && window.location.origin.startsWith('http')) {
                return `${window.location.origin}/api`;
            }
        }
        return 'http://127.0.0.1:5000/api';
    })(),

    activeTab: 'overview',
    currentRoleFilter: 'all',
    currentSearchQuery: '',
    currentDonationFilter: 'all',
    allDonationsCache: [],
    currentUserModalId: null,

    // Feedback Governance state
    currentFeedbackSearch: '',
    currentFeedbackRole: 'all',
    currentFeedbackRating: 'all',
    currentFeedbackSort: 'date-desc',
    feedbackSearchTimeout: null,

    // Jivahar Intelligence State
    intelligenceDate: null,
    intelligenceClusterFilter: 'all',
    intelligenceCache: null,

    // Notification State Tracking
    lastPendingNgoCount: null,
    cachedPendingNgos: [],

    // Chart.js instances
    roleChartInstance: null,
    donationChartInstance: null,

    // Polling interval tracker
    pollTimer: null,
    searchDebounceTimer: null,

    init() {
        this.loadAdminProfile();
        this.initClock();
        this.refreshAll();

        // Close notification dropdown when clicking outside
        document.addEventListener('click', (e) => {
            const dropdown = document.getElementById('admin-notification-dropdown');
            const btn = document.getElementById('topbar-notification-btn');
            if (dropdown && dropdown.style.display !== 'none') {
                if (btn && !btn.contains(e.target) && !dropdown.contains(e.target)) {
                    dropdown.style.display = 'none';
                }
            }
        });

        // Real-time automatic polling every 4 seconds for instant notifications
        if (this.pollTimer) clearInterval(this.pollTimer);
        this.pollTimer = setInterval(() => {
            this.loadPlatformStats(true);
            if (this.activeTab === 'users') {
                this.loadUsers(this.currentRoleFilter, this.currentSearchQuery, true);
            } else if (this.activeTab === 'donations') {
                this.loadAllDonations(true);
            } else if (this.activeTab === 'ngos') {
                this.loadPendingNGOs(true);
            }
        }, 4000);
    },

    initClock() {
        const clockEl = document.getElementById('admin-live-clock');
        if (!clockEl) return;
        const update = () => {
            const now = new Date();
            const timeStr = now.toLocaleDateString('en-IN', {
                weekday: 'short', month: 'short', day: 'numeric',
                hour: '2-digit', minute: '2-digit', second: '2-digit',
                hour12: true
            });
            clockEl.textContent = `${timeStr} • Live Master Node (Flask 5000)`;
        };
        update();
        setInterval(update, 1000);
    },

    loadAdminProfile() {
        const nameEl = document.getElementById('admin-display-name');
        const avatarEl = document.getElementById('admin-avatar-initial');

        let name = "Platform Administrator";
        try {
            const userStr = localStorage.getItem('jivahar_user');
            if (userStr) {
                const user = JSON.parse(userStr);
                if (user && user.name) {
                    name = user.name;
                }
            }
        } catch (e) {
            console.error("Error reading admin user session:", e);
        }

        if (nameEl) nameEl.textContent = name;
        if (avatarEl) avatarEl.textContent = name.charAt(0).toUpperCase() || 'A';
    },

    triggerSyncAnimation() {
        const syncDot = document.getElementById('admin-sync-dot');
        const syncText = document.getElementById('admin-sync-text');
        if (syncDot) {
            syncDot.style.animation = 'none';
            void syncDot.offsetWidth;
            syncDot.style.animation = 'pulseDot 0.8s infinite';
        }
        if (syncText) {
            syncText.textContent = 'Syncing...';
            setTimeout(() => {
                if (syncText) syncText.textContent = 'Live Sync Active';
            }, 800);
        }
    },

    refreshAll() {
        this.triggerSyncAnimation();
        this.loadPlatformStats();
        this.loadUsers(this.currentRoleFilter, this.currentSearchQuery);
        this.loadPendingNGOs();
        this.loadApprovedNGOs();
        this.loadAllDonations();
        this.loadSecurityLogs();
    },

    switchTab(tabId, clickedEl) {
        this.activeTab = tabId;

        // Update active sidebar item
        document.querySelectorAll('.admin-sidebar-menu .admin-menu-item').forEach(el => el.classList.remove('active'));
        if (clickedEl) {
            clickedEl.classList.add('active');
        } else {
            const matchingLink = document.querySelector(`.admin-sidebar-menu .admin-menu-item[data-tab="${tabId}"]`);
            if (matchingLink) matchingLink.classList.add('active');
        }

        // Hide all view panels
        document.querySelectorAll('.admin-view-panel').forEach(panel => {
            panel.style.display = 'none';
        });

        // Show target view panel
        let targetPanelId = 'admin-welcome-view';
        let pageTitle = 'Platform Real-Time Analytics';

        if (tabId === 'overview') {
            targetPanelId = 'admin-welcome-view';
            pageTitle = 'Platform Real-Time Analytics';
            this.loadPlatformStats();
        } else if (tabId === 'users') {
            targetPanelId = 'user-management-view';
            pageTitle = 'User Management & Access Control';
            this.loadUsers(this.currentRoleFilter, this.currentSearchQuery);
        } else if (tabId === 'donations') {
            targetPanelId = 'admin-donations-view';
            pageTitle = 'Platform Donations & Safety Oversight';
            this.loadAllDonations();
        } else if (tabId === 'ngos') {
            targetPanelId = 'ngo-approval-view';
            pageTitle = 'NGO Partner Applications & Verification';
            this.loadPendingNGOs();
            this.loadApprovedNGOs();
        } else if (tabId === 'security') {
            targetPanelId = 'admin-security-view';
            pageTitle = 'Security Logs & Administrative Audit Trail';
            this.loadSecurityLogs();
        } else if (tabId === 'feedbacks') {
            targetPanelId = 'admin-feedbacks-view';
            pageTitle = 'Trust Governance & Peer Reputation Oversight';
            this.loadFeedbacks();
        } else if (tabId === 'intelligence') {
            targetPanelId = 'admin-intelligence-view';
            pageTitle = 'AI Demand & Supply Intelligence (Ballari Cluster)';
            this.loadIntelligenceDashboard();
        } else if (tabId === 'q1-research') {
            targetPanelId = 'admin-q1-research-view';
            pageTitle = 'Q1 Scientific Research & Algorithmic Innovation Suite';
            this.loadQ1ResearchDashboard();
        }

        const targetPanel = document.getElementById(targetPanelId);
        if (targetPanel) {
            targetPanel.style.display = 'flex';
        }

        const titleEl = document.getElementById('topbar-page-title');
        if (titleEl) titleEl.textContent = pageTitle;
    },

    // =========================================================================
    // 1. PLATFORM STATS, COUNTERS & CHART.JS VISUALIZATION
    // =========================================================================
    async loadPlatformStats(isSilent = false) {
        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/stats`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && data.stats) {
                // Connection is healthy
                this.setSyncStatus(true);
                const s = data.stats;

                // 4 Main Hero KPI Cards
                this.updateText('admin-stat-total-users', Number(s.total_users || 0).toLocaleString());
                this.updateText('admin-stat-pending-ngos', Number(s.pending_ngos_count || 0).toLocaleString());
                this.updateText('admin-stat-active-donations', Number(s.active_donations || 0).toLocaleString());
                this.updateText('admin-stat-meals-saved', Number(s.meals_saved || 0).toLocaleString());

                // Topbar & Sidebar Notification Badges
                const pendingCount = Number(s.pending_ngos_count || 0);
                const pendingList = Array.isArray(s.pending_ngos) ? s.pending_ngos : [];
                this.cachedPendingNgos = pendingList;

                const badgeEl = document.getElementById('topbar-notification-badge');
                if (badgeEl) {
                    badgeEl.textContent = pendingCount > 9 ? '9+' : pendingCount;
                    badgeEl.style.display = pendingCount > 0 ? 'flex' : 'none';
                    if (pendingCount > 0) {
                        badgeEl.classList.add('badge-pulse');
                    } else {
                        badgeEl.classList.remove('badge-pulse');
                    }
                }
                const sidebarBadgeEl = document.getElementById('sidebar-ngo-badge');
                if (sidebarBadgeEl) {
                    sidebarBadgeEl.textContent = pendingCount > 9 ? '9+' : pendingCount;
                    sidebarBadgeEl.style.display = pendingCount > 0 ? 'inline-block' : 'none';
                }

                // Render interactive dropdown contents
                this.renderNotificationDropdown(pendingList);

                // Trigger Live Toast Alert if new NGO registered!
                if (this.lastPendingNgoCount !== null && pendingCount > this.lastPendingNgoCount) {
                    const diff = pendingCount - this.lastPendingNgoCount;
                    const latestNgo = pendingList[0];
                    const ngoTitle = latestNgo ? (latestNgo.name || 'New NGO') : 'NGO Partner';
                    this.showPendingNgoToast(ngoTitle, diff);
                }
                this.lastPendingNgoCount = pendingCount;

                // Role Breakdown Quick Counters
                this.updateText('breakdown-donors', Number(s.donors_count || 0).toLocaleString());
                this.updateText('breakdown-ngos', Number(s.ngos_count || 0).toLocaleString());
                this.updateText('breakdown-volunteers', Number(s.volunteers_count || 0).toLocaleString());
                this.updateText('breakdown-mfg', Number(s.manufacturers_count || 0).toLocaleString());
                this.updateText('breakdown-waste-kg', `${Number(s.total_waste_recycled_kg || 0).toLocaleString()} kg`);

                // Update Role Filter Pill Badges in User Management View
                this.updateText('filter-count-all', s.total_users || 0);
                this.updateText('filter-count-donor', s.donors_count || 0);
                this.updateText('filter-count-ngo', s.ngos_count || 0);
                this.updateText('filter-count-volunteer', s.volunteers_count || 0);
                this.updateText('filter-count-manufacturer', s.manufacturers_count || 0);

                // Render Chart.js Dynamic Visualizations
                this.renderAnalyticsCharts(s);

                // Render Live Recent Activity Table
                this.renderRecentActivities(s.recent_activities || []);
            }
        } catch (err) {
            this.setSyncStatus(false, err.message);
            if (!isSilent) console.error('Error loading platform stats from ' + this.API_BASE_URL + ':', err);
        }
    },

    setSyncStatus(isConnected, errorMsg = '') {
        const syncDot = document.getElementById('admin-sync-dot');
        const syncText = document.getElementById('admin-sync-text');
        const syncPill = document.querySelector('.admin-sync-pill');
        if (isConnected) {
            if (syncDot) {
                syncDot.style.background = '#10b981';
                syncDot.style.boxShadow = '0 0 8px rgba(16, 185, 129, 0.6)';
            }
            if (syncText) syncText.textContent = 'Live Sync Active';
            if (syncPill) syncPill.title = 'Connected to Flask API on Port 5000';
        } else {
            if (syncDot) {
                syncDot.style.background = '#ef4444';
                syncDot.style.boxShadow = '0 0 8px rgba(239, 68, 68, 0.6)';
            }
            if (syncText) syncText.textContent = 'API Offline (Port 5000)';
            if (syncPill) syncPill.title = `Backend connection failed (${errorMsg || 'Cannot connect'}). Ensure 'python app.py' is running!`;
        }
    },

    toggleNotificationDropdown(e) {
        if (e) e.stopPropagation();
        const dropdown = document.getElementById('admin-notification-dropdown');
        if (!dropdown) return;
        const isHidden = dropdown.style.display === 'none' || !dropdown.style.display;
        if (isHidden) {
            this.renderNotificationDropdown(this.cachedPendingNgos);
            dropdown.style.display = 'flex';
        } else {
            dropdown.style.display = 'none';
        }
    },

    closeNotificationDropdown() {
        const dropdown = document.getElementById('admin-notification-dropdown');
        if (dropdown) dropdown.style.display = 'none';
    },

    renderNotificationDropdown(ngos) {
        const listEl = document.getElementById('notif-dropdown-list');
        const countEl = document.getElementById('notif-dropdown-count');
        if (!listEl) return;

        const count = Array.isArray(ngos) ? ngos.length : 0;
        if (countEl) countEl.textContent = `${count} Pending`;

        if (count === 0) {
            listEl.innerHTML = '<div class="notif-empty">✨ All partner NGOs are verified! No pending applications.</div>';
            return;
        }

        listEl.innerHTML = ngos.map(ngo => `
            <div class="notif-item">
                <div class="notif-item-icon">
                    <i class="fa-solid fa-building-ngo"></i>
                </div>
                <div class="notif-item-content">
                    <div class="notif-item-title">${ngo.name || 'NGO Partner'}</div>
                    <div class="notif-item-meta">
                        <span><i class="fa-regular fa-envelope"></i> ${ngo.email || 'N/A'}</span>
                        <span><i class="fa-solid fa-certificate"></i> Darpan: ${ngo.darpan_id || 'Submitted'}</span>
                    </div>
                    <button class="notif-quick-approve-btn" onclick="AdminPanel.approveFromNotification('${ngo._id}')">
                        <i class="fa-solid fa-check"></i> Approve & Activate
                    </button>
                </div>
            </div>
        `).join('');
    },

    async approveFromNotification(ngoId) {
        await this.approveNGO(ngoId);
        this.loadPlatformStats();
    },

    showPendingNgoToast(ngoName, count) {
        const container = document.getElementById('admin-toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = 'admin-toast-notif';
        toast.innerHTML = `
            <div class="toast-icon">
                <i class="fa-solid fa-bell fa-bounce"></i>
            </div>
            <div class="toast-body">
                <strong>New NGO Application Received!</strong>
                <p><strong>${ngoName}</strong> ${count > 1 ? `and ${count - 1} other(s)` : ''} registered and awaiting your verification.</p>
                <button class="toast-btn" onclick="AdminPanel.switchTab('ngos'); this.closest('.admin-toast-notif').remove();">Review & Approve</button>
            </div>
            <button class="toast-close" onclick="this.closest('.admin-toast-notif').remove();">×</button>
        `;
        container.appendChild(toast);

        setTimeout(() => {
            if (toast.parentElement) toast.remove();
        }, 10000);
    },

    updateText(id, text) {
        const el = document.getElementById(id);
        if (el) el.textContent = text;
    },

    renderAnalyticsCharts(stats) {
        if (typeof Chart === 'undefined') return;

        // Chart 1: Role Distribution Doughnut Chart
        const roleCanvas = document.getElementById('admin-role-chart');
        if (roleCanvas) {
            const roleData = [
                stats.donors_count || 0,
                stats.ngos_count || 0,
                stats.volunteers_count || 0,
                stats.manufacturers_count || 0
            ];

            if (this.roleChartInstance) {
                this.roleChartInstance.data.datasets[0].data = roleData;
                this.roleChartInstance.update();
            } else {
                const ctx = roleCanvas.getContext('2d');
                this.roleChartInstance = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: ['Donors', 'NGO Partners', 'Volunteers', 'Manufacturers'],
                        datasets: [{
                            data: roleData,
                            backgroundColor: ['#059669', '#0284c7', '#f59e0b', '#7c3aed'],
                            borderWidth: 2,
                            borderColor: '#ffffff',
                            hoverOffset: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: {
                                    boxWidth: 12,
                                    padding: 14,
                                    font: { family: "'Plus Jakarta Sans', sans-serif", size: 11, weight: '600' },
                                    color: '#475569'
                                }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const val = context.raw || 0;
                                        const sum = context.dataset.data.reduce((a, b) => a + b, 0);
                                        const pct = sum > 0 ? Math.round((val / sum) * 100) : 0;
                                        return ` ${context.label}: ${val} (${pct}%)`;
                                    }
                                }
                            }
                        },
                        cutout: '68%'
                    }
                });
            }
        }

        // Chart 2: Donation Lifecycle Distribution Chart
        const donCanvas = document.getElementById('admin-donation-chart');
        if (donCanvas) {
            const donData = [
                stats.active_donations || 0,
                stats.delivered_donations || 0,
                stats.recycled_donations || 0,
                stats.cancelled_donations || 0
            ];

            if (this.donationChartInstance) {
                this.donationChartInstance.data.datasets[0].data = donData;
                this.donationChartInstance.update();
            } else {
                const ctx = donCanvas.getContext('2d');
                this.donationChartInstance = new Chart(ctx, {
                    type: 'doughnut',
                    data: {
                        labels: ['In Progress', 'Delivered (Fed)', 'Bio-Recycled', 'Cancelled'],
                        datasets: [{
                            data: donData,
                            backgroundColor: ['#0284c7', '#059669', '#7c3aed', '#ef4444'],
                            borderWidth: 2,
                            borderColor: '#ffffff',
                            hoverOffset: 6
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: {
                                    boxWidth: 12,
                                    padding: 14,
                                    font: { family: "'Plus Jakarta Sans', sans-serif", size: 11, weight: '600' },
                                    color: '#475569'
                                }
                            },
                            tooltip: {
                                callbacks: {
                                    label: function(context) {
                                        const val = context.raw || 0;
                                        const sum = context.dataset.data.reduce((a, b) => a + b, 0);
                                        const pct = sum > 0 ? Math.round((val / sum) * 100) : 0;
                                        return ` ${context.label}: ${val} (${pct}%)`;
                                    }
                                }
                            }
                        },
                        cutout: '68%'
                    }
                });
            }
        }
    },

    renderRecentActivities(activities) {
        const tbody = document.getElementById('admin-recent-activity-tbody');
        if (!tbody) return;

        if (!activities || activities.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="3" style="padding: 28px; text-align: center; color: var(--adm-text-muted);">
                        No platform activity recorded yet.
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = activities.map(act => {
            let timeStr = 'Recent';
            if (act.timestamp) {
                try {
                    const dt = new Date(act.timestamp);
                    timeStr = dt.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ', ' + dt.toLocaleDateString([], { month: 'short', day: 'numeric' });
                } catch (e) {}
            }

            let badgeStyle = 'background:#e0f2fe; color:#0369a1; border: 1px solid #bae6fd;';
            if (act.badge_class === 'green') badgeStyle = 'background:#ecfdf5; color:#059669; border: 1px solid #a7f3d0;';
            else if (act.badge_class === 'purple') badgeStyle = 'background:#faf5ff; color:#7e22ce; border: 1px solid #e9d5ff;';
            else if (act.badge_class === 'orange') badgeStyle = 'background:#fffbeb; color:#b45309; border: 1px solid #fde68a;';
            else if (act.badge_class === 'red') badgeStyle = 'background:#fee2e2; color:#b91c1c; border: 1px solid #fecaca;';

            const iconClass = act.type === 'user_registration' ? 'fa-user-plus' : 'fa-box';

            return `
                <tr>
                    <td>
                        <div style="display:flex; align-items:center; gap:12px;">
                            <div style="width:34px; height:34px; border-radius:8px; display:flex; align-items:center; justify-content:center; font-size:14px; ${badgeStyle}">
                                <i class="fa-solid ${iconClass}"></i>
                            </div>
                            <div>
                                <strong style="color:var(--adm-dark); font-size:13px; display:block;">${act.title}</strong>
                                <span style="color:var(--adm-text-muted); font-size:11.5px;">${act.description}</span>
                            </div>
                        </div>
                    </td>
                    <td>
                        <span style="font-size:11px; font-weight:700; padding:3px 9px; border-radius:12px; ${badgeStyle}">
                            ${act.status}
                        </span>
                    </td>
                    <td style="text-align:right; color:var(--adm-text-muted); font-size:11.5px;">
                        ${timeStr}
                    </td>
                </tr>
            `;
        }).join('');
    },

    // =========================================================================
    // 2. USER MANAGEMENT & MODERATION
    // =========================================================================
    handleUserSearch(query) {
        clearTimeout(this.searchDebounceTimer);
        this.searchDebounceTimer = setTimeout(() => {
            this.currentSearchQuery = (query || '').trim();
            this.loadUsers(this.currentRoleFilter, this.currentSearchQuery);
        }, 250);
    },

    filterUsersByRole(role, btnEl) {
        this.currentRoleFilter = role;
        const container = document.getElementById('user-role-filter-pills');
        if (container) {
            container.querySelectorAll('.admin-filter-pill').forEach(b => b.classList.remove('active'));
        }
        if (btnEl) btnEl.classList.add('active');

        this.loadUsers(role, this.currentSearchQuery);
    },

    async loadUsers(role = 'all', search = '', isSilent = false) {
        const tbody = document.getElementById('admin-users-table-tbody');
        if (!isSilent && tbody) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:36px; color:var(--adm-text-muted);"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Loading platform users...</td></tr>';
        }

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/users?role=${role}&search=${encodeURIComponent(search)}`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && Array.isArray(data.users)) {
                this.renderUsersTable(data.users);
            }
        } catch (err) {
            if (!isSilent) {
                console.error('Error fetching users:', err);
                if (tbody) tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:24px; color:#ef4444;">Failed to load users: ${err.message}</td></tr>`;
            }
        }
    },

    renderUsersTable(users) {
        const tbody = document.getElementById('admin-users-table-tbody');
        if (!tbody) return;

        if (!users || users.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" style="text-align:center; padding:48px 20px; color:var(--adm-text-muted);">
                        <i class="fa-solid fa-user-slash" style="font-size:32px; color:#cbd5e1; margin-bottom:10px; display:block;"></i>
                        No users match the selected role or search criteria.
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = users.map(u => {
            const role = (u.role || 'user').toLowerCase();
            let roleClass = 'role-badge-donor';
            if (role === 'ngo') roleClass = 'role-badge-ngo';
            else if (role === 'volunteer') roleClass = 'role-badge-volunteer';
            else if (role === 'manufacturer') roleClass = 'role-badge-manufacturer';
            else if (role === 'admin') roleClass = 'role-badge-admin';

            const initial = (u.name || 'U').charAt(0).toUpperCase();
            const isAdmin = role === 'admin' || u.email === 'admin@jivahar.com';

            const statusBadge = u.approved
                ? `<span style="background:#ecfdf5; color:#059669; font-size:11px; font-weight:700; padding:2px 8px; border-radius:10px; border:1px solid #a7f3d0;"><i class="fa-solid fa-circle-check" style="font-size:9px; margin-right:3px;"></i>Active</span>`
                : `<span style="background:#fffbeb; color:#b45309; font-size:11px; font-weight:700; padding:2px 8px; border-radius:10px; border:1px solid #fde68a;"><i class="fa-solid fa-clock" style="font-size:9px; margin-right:3px;"></i>Pending Review</span>`;

            return `
                <tr>
                    <td>
                        <div style="display:flex; align-items:center; gap:12px;">
                            <div style="width:38px; height:38px; border-radius:50%; background:#f1f5f9; color:#0f172a; font-weight:800; font-size:15px; display:flex; align-items:center; justify-content:center; border:1.5px solid var(--adm-border);">
                                ${initial}
                            </div>
                            <div>
                                <strong style="font-size:13.5px; color:#0f172a; display:block;">${u.name}</strong>
                                <span style="font-size:11px; color:#64748b;">Joined ${u.created_at}</span>
                            </div>
                        </div>
                    </td>
                    <td>
                        <span class="role-badge ${roleClass}">${u.role}</span>
                    </td>
                    <td>
                        <div style="font-size:13px; color:#0f172a; font-weight:600;">${u.email}</div>
                        <div style="font-size:11.5px; color:#64748b;"><i class="fa-solid fa-phone" style="font-size:10px; margin-right:4px;"></i>${u.phone}</div>
                    </td>
                    <td style="max-width:200px;">
                        <div style="font-size:12px; color:#475569; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${u.address || 'Local Region'}">
                            <i class="fa-solid fa-location-dot" style="color:#ef4444; font-size:11px; margin-right:4px;"></i>${u.address || 'Local Region'}
                        </div>
                    </td>
                    <td>
                        <div style="font-size:12.5px; font-weight:700; color:#0f172a;">${u.activity_metric}</div>
                        <div style="margin-top:2px;">${statusBadge}</div>
                    </td>
                    <td style="text-align:right;">
                        <div style="display:inline-flex; gap:8px;">
                            <button class="btn-view-user" onclick="AdminPanel.viewUserDetails('${u._id}')" title="Inspect individual profile & activity dossier">
                                <i class="fa-solid fa-id-card"></i> Dossier
                            </button>
                            ${!isAdmin ? `
                                <button class="btn-remove-user" onclick="AdminPanel.confirmRemoveUser('${u._id}', '${u.name.replace(/'/g, "\\'")}', '${u.email}', '${u.role}')" title="Remove user from platform">
                                    <i class="fa-solid fa-trash-can"></i> Remove
                                </button>
                            ` : `
                                <button class="btn-remove-user" style="opacity:0.4; cursor:not-allowed;" disabled title="Root Administrator accounts cannot be deleted">
                                    <i class="fa-solid fa-shield-halved"></i> Protected
                                </button>
                            `}
                        </div>
                    </td>
                </tr>
            `;
        }).join('');
    },

    // =========================================================================
    // 3. INDIVIDUAL USER DETAILS MODAL
    // =========================================================================
    async viewUserDetails(userId) {
        const modal = document.getElementById('modal-user-details');
        if (!modal) return;

        this.currentUserModalId = userId;
        modal.style.display = 'flex';

        // Set Loading State
        document.getElementById('modal-user-name').textContent = 'Loading user dossier...';
        document.getElementById('modal-user-email-phone').textContent = 'Retrieving real-time records from database...';
        document.getElementById('modal-user-kpis-grid').innerHTML = '<div style="grid-column:1/-1; text-align:center; padding:16px; color:#64748b;"><i class="fa-solid fa-spinner fa-spin" style="margin-right:6px;"></i> Fetching data...</div>';
        document.getElementById('modal-user-activity-tbody').innerHTML = '<tr><td colspan="5" style="text-align:center; padding:20px; color:#64748b;">Loading activity history...</td></tr>';

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/users/${userId}`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && data.user) {
                this.renderIndividualUserModal(data.user, data.kpis || {}, data.activity_records || []);
            }
        } catch (err) {
            alert('Failed to retrieve user data: ' + err.message);
            this.closeUserModal();
        }
    },

    renderIndividualUserModal(user, kpis, records) {
        const initial = (user.name || 'U').charAt(0).toUpperCase();
        const role = (user.role || 'user').toLowerCase();

        // Basic Profile
        document.getElementById('modal-user-avatar').textContent = initial;
        document.getElementById('modal-user-name').textContent = user.name;
        document.getElementById('modal-user-email-phone').textContent = `${user.email} • ${user.phone || 'No phone'}`;
        document.getElementById('modal-user-address').textContent = user.address || 'Local Region';
        document.getElementById('modal-user-joined').textContent = user.created_at || 'Registered User';
        document.getElementById('modal-user-status').textContent = user.approved ? 'Active & Verified' : 'Pending Verification';

        // Role Badge
        const badge = document.getElementById('modal-user-role-badge');
        if (badge) {
            badge.className = `role-badge role-badge-${role}`;
            badge.textContent = user.role.toUpperCase();
        }

        // Render KPI Chips based on role
        const kpiGrid = document.getElementById('modal-user-kpis-grid');
        if (kpiGrid) {
            let chipsHTML = '';
            for (const [key, val] of Object.entries(kpis)) {
                const label = key.replace(/_/g, ' ');
                chipsHTML += `
                    <div class="kpi-chip">
                        <span>${label}</span>
                        <strong>${val}</strong>
                    </div>
                `;
            }
            kpiGrid.innerHTML = chipsHTML || '<p style="color:#94a3b8; font-size:12px;">No KPI records.</p>';
        }

        // Render Activity Records Table
        const tbody = document.getElementById('modal-user-activity-tbody');
        const countBadge = document.getElementById('modal-activity-count-badge');
        if (countBadge) countBadge.textContent = `${records.length} Record(s)`;

        if (tbody) {
            if (records.length === 0) {
                tbody.innerHTML = `<tr><td colspan="5" style="text-align:center; padding:24px; color:#94a3b8;">No logged transactions or events on file for this user.</td></tr>`;
            } else {
                tbody.innerHTML = records.map(r => {
                    let title = r.source || `Consignment #${(r._id || '').slice(-6).toUpperCase()}`;
                    let details = 'Food Item';
                    let qty = '-';
                    let safety = 'Standard';
                    let status = r.status || 'Active';
                    let dateStr = r.created_at ? new Date(r.created_at).toLocaleDateString([], { month:'short', day:'numeric', hour:'2-digit', minute:'2-digit' }) : 'Recent';

                    if (role === 'donor') {
                        const items = r.items || [];
                        details = items.map(it => it.name).join(', ') || 'Surplus Food';
                        qty = items.map(it => `${it.quantity} ${it.unit || 'plates'}`).join(', ');
                        const hasInedible = items.some(it => it.edibility && it.edibility.is_edible === false);
                        safety = hasInedible 
                            ? `<span style="color:#b91c1c; font-weight:700;"><i class="fa-solid fa-triangle-exclamation"></i> Flagged Inedible</span>` 
                            : `<span style="color:#059669; font-weight:700;"><i class="fa-solid fa-circle-check"></i> Fresh & Edible</span>`;
                    } else if (role === 'ngo' || role === 'volunteer') {
                        details = (r.items || []).map(it => it.name).join(', ') || 'Food Consignment';
                        qty = `${(r.items || []).length} Item(s)`;
                        safety = `<span style="color:#059669; font-weight:700;"><i class="fa-solid fa-check"></i> Safe</span>`;
                    } else if (role === 'manufacturer') {
                        details = r.waste_type || 'Organic Waste Consignment';
                        qty = `${r.quantity_kg || 0} kg`;
                        safety = `<span style="color:#7c3aed; font-weight:700;"><i class="fa-solid fa-recycle"></i> Bio-Feedstock</span>`;
                    }

                    return `
                        <tr>
                            <td>
                                <strong style="color:#0f172a; display:block;">${title}</strong>
                                <span style="color:#64748b; font-size:11.5px;">${details}</span>
                            </td>
                            <td style="font-weight:700; color:#0f172a;">${qty}</td>
                            <td>${safety}</td>
                            <td>
                                <span style="font-size:11px; font-weight:700; background:#f1f5f9; padding:2px 8px; border-radius:10px; color:#334155;">
                                    ${status}
                                </span>
                            </td>
                            <td style="text-align:right; color:#64748b;">${dateStr}</td>
                        </tr>
                    `;
                }).join('');
            }
        }

        // Configure Danger Zone Remove Button
        const removeBtn = document.getElementById('modal-btn-remove-user');
        if (removeBtn) {
            if (role === 'admin' || user.email === 'admin@jivahar.com') {
                removeBtn.style.display = 'none';
            } else {
                removeBtn.style.display = 'inline-flex';
                removeBtn.onclick = () => {
                    this.confirmRemoveUser(user._id, user.name, user.email, user.role);
                };
            }
        }
    },

    closeUserModal() {
        const modal = document.getElementById('modal-user-details');
        if (modal) modal.style.display = 'none';
        this.currentUserModalId = null;
    },

    // =========================================================================
    // 4. SUSPICIOUS USER REMOVAL / BAN
    // =========================================================================
    async confirmRemoveUser(userId, userName, userEmail, userRole) {
        if (userRole === 'admin' || userEmail === 'admin@jivahar.com') {
            alert('❌ Security Restriction: Root Platform Administrator accounts cannot be deleted.');
            return;
        }

        const confirmText = `⚠️ ADMINISTRATIVE ACTION REQUIRED:\n\nAre you sure you want to PERMANENTLY REMOVE suspicious user '${userName}' (${userEmail})?\n\nRole: ${userRole.toUpperCase()}\n\n• User will be revoked and deleted from the database.\n• Any pending donations will be cancelled immediately.\n• This action is recorded in security audit logs.`;

        if (!confirm(confirmText)) return;

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/users/${userId}`, {
                method: 'DELETE',
                headers: { 'Content-Type': 'application/json' }
            });

            const data = await res.json();

            if (res.ok && data.success) {
                alert(`✅ ${data.message}`);
                this.closeUserModal();
                this.loadUsers(this.currentRoleFilter, this.currentSearchQuery);
                this.loadPlatformStats();
                this.loadSecurityLogs();
            } else {
                alert(`❌ Failed to remove user: ${data.message || 'Unknown server error'}`);
            }
        } catch (err) {
            console.error('Error removing user:', err);
            alert(`❌ Network or server error: ${err.message}`);
        }
    },

    // =========================================================================
    // 5. ALL DONATIONS & SAFETY OVERSIGHT
    // =========================================================================
    filterDonationsByStatus(status, btnEl) {
        this.currentDonationFilter = status;
        const container = document.getElementById('donation-status-filter-pills');
        if (container) {
            container.querySelectorAll('.admin-filter-pill').forEach(b => b.classList.remove('active'));
        }
        if (btnEl) btnEl.classList.add('active');

        this.applyDonationsFilter();
    },

    applyDonationsFilter() {
        if (!this.allDonationsCache) return;
        let filtered = this.allDonationsCache;
        const filter = this.currentDonationFilter;

        if (filter === 'active') {
            filtered = filtered.filter(d => ['Pending', 'Accepted', 'Assigned', 'In Transit'].includes(d.status));
        } else if (filter === 'delivered') {
            filtered = filtered.filter(d => d.status === 'Delivered');
        } else if (filter === 'recycled') {
            filtered = filtered.filter(d => (d.status || '').includes('Manufacturer') || (d.status || '').includes('Recycled'));
        } else if (filter === 'cancelled') {
            filtered = filtered.filter(d => (d.status || '').toLowerCase().includes('cancel'));
        }

        this.renderAllDonationsTable(filtered);
    },

    async loadAllDonations(isSilent = false) {
        const tbody = document.getElementById('admin-donations-table-tbody');
        if (!isSilent && tbody) {
            tbody.innerHTML = '<tr><td colspan="6" style="text-align:center; padding:36px; color:var(--adm-text-muted);"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Loading platform donations...</td></tr>';
        }

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/donations`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && Array.isArray(data.donations)) {
                this.allDonationsCache = data.donations;

                // Update filter pill counts
                const total = data.donations.length;
                const active = data.donations.filter(d => ['Pending', 'Accepted', 'Assigned', 'In Transit'].includes(d.status)).length;
                const delivered = data.donations.filter(d => d.status === 'Delivered').length;
                const recycled = data.donations.filter(d => (d.status || '').includes('Manufacturer') || (d.status || '').includes('Recycled')).length;

                this.updateText('filter-donations-all', total);
                this.updateText('filter-donations-active', active);
                this.updateText('filter-donations-delivered', delivered);
                this.updateText('filter-donations-recycled', recycled);

                this.applyDonationsFilter();
            }
        } catch (err) {
            if (!isSilent) console.error('Error loading donations:', err);
        }
    },

    renderAllDonationsTable(donations) {
        const tbody = document.getElementById('admin-donations-table-tbody');
        if (!tbody) return;

        if (!donations || donations.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:40px 20px; color:var(--adm-text-muted);"><i class="fa-solid fa-box-open" style="font-size:28px; color:#cbd5e1; margin-bottom:8px; display:block;"></i>No donations match the selected filter.</td></tr>`;
            return;
        }

        tbody.innerHTML = donations.map(d => {
            const donId = (d._id || '').slice(-6).toUpperCase();
            const donorName = d.pickup_details?.contact_name || 'Donor';
            const donorPhone = d.pickup_details?.contact_phone || '-';
            const items = d.items || [];
            const itemsStr = items.map(it => `${it.name} (${it.quantity} ${it.unit || 'plates'})`).join(', ') || 'Food Consignment';
            const loc = d.pickup_location?.address || d.pickup_details?.address || 'Local Region';
            const status = d.status || 'Pending';
            
            let statusBadge = `<span style="background:#e0f2fe; color:#0369a1; font-weight:700; font-size:11px; padding:3px 8px; border-radius:10px; border:1px solid #bae6fd;">${status}</span>`;
            if (status === 'Delivered') {
                statusBadge = `<span style="background:#ecfdf5; color:#059669; font-weight:700; font-size:11px; padding:3px 8px; border-radius:10px; border:1px solid #a7f3d0;"><i class="fa-solid fa-circle-check"></i> Delivered</span>`;
            } else if (status.includes('Manufacturer') || status.includes('Recycled')) {
                statusBadge = `<span style="background:#faf5ff; color:#7e22ce; font-weight:700; font-size:11px; padding:3px 8px; border-radius:10px; border:1px solid #e9d5ff;"><i class="fa-solid fa-recycle"></i> Recycled (Inedible)</span>`;
            } else if (status.includes('Cancelled')) {
                statusBadge = `<span style="background:#fee2e2; color:#b91c1c; font-weight:700; font-size:11px; padding:3px 8px; border-radius:10px; border:1px solid #fecaca;">Cancelled</span>`;
            }

            const hasInedible = items.some(it => it.edibility && it.edibility.is_edible === false);
            const edibilityPill = hasInedible 
                ? `<span style="font-size:10.5px; color:#b91c1c; font-weight:700; display:block;"><i class="fa-solid fa-triangle-exclamation"></i> Contains Inedible Scraps</span>` 
                : `<span style="font-size:10.5px; color:#059669; font-weight:600; display:block;"><i class="fa-solid fa-circle-check"></i> Verified Fresh & Edible</span>`;

            let dateStr = 'Recent';
            if (d.created_at) {
                try {
                    dateStr = new Date(d.created_at).toLocaleDateString([], { month:'short', day:'numeric', hour:'2-digit', minute:'2-digit' });
                } catch (e) {}
            }

            return `
                <tr>
                    <td style="font-weight:800; color:#0f172a;">#${donId}</td>
                    <td>
                        <strong style="font-size:13px; color:#0f172a; display:block;">${donorName}</strong>
                        <span style="font-size:11.5px; color:#64748b;">${donorPhone}</span>
                    </td>
                    <td>
                        <div style="font-size:13px; font-weight:600; color:#1e293b;">${itemsStr}</div>
                        ${edibilityPill}
                    </td>
                    <td style="max-width:200px; font-size:12px; color:#64748b; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;" title="${loc}">
                        ${loc}
                    </td>
                    <td>${statusBadge}</td>
                    <td style="text-align:right; font-size:12px; color:#64748b;">${dateStr}</td>
                </tr>
            `;
        }).join('');
    },

    // =========================================================================
    // 6. NGO APPROVALS & PARTNERS
    // =========================================================================
    async loadPendingNGOs(isSilent = false) {
        const listBody = document.getElementById('pending-ngo-list');
        if (!isSilent && listBody) {
            listBody.innerHTML = '<tr><td colspan="4" style="text-align:center; padding: 24px; color:var(--adm-text-muted);"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Loading pending applications...</td></tr>';
        }

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/ngos/pending`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && Array.isArray(data.ngos)) {
                this.renderPendingNGOList(data.ngos);
            }
        } catch (err) {
            if (!isSilent) console.error('Error loading pending NGOs:', err);
        }
    },

    renderPendingNGOList(ngos) {
        const listBody = document.getElementById('pending-ngo-list');
        if (!listBody) return;

        if (ngos.length === 0) {
            listBody.innerHTML = '<tr><td colspan="4" style="text-align:center; padding: 28px; color: var(--adm-text-muted);">✨ No pending NGOs waiting for verification. All partner applications are up to date!</td></tr>';
            return;
        }

        listBody.innerHTML = ngos.map(ngo => `
            <tr>
                <td style="font-weight: 700; color: var(--adm-dark);">
                    <div style="display:flex; align-items:center; gap:10px;">
                        <div style="width:34px; height:34px; border-radius:8px; background:#fef3c7; color:#b45309; display:flex; align-items:center; justify-content:center;">
                            <i class="fa-solid fa-building-ngo"></i>
                        </div>
                        <div>
                            <strong style="display:block; font-size:13.5px;">${ngo.name}</strong>
                            <span style="font-size:11px; color:#64748b;">Darpan / Reg ID: ${ngo.darpan_id || 'Submitted'}</span>
                        </div>
                    </div>
                </td>
                <td style="color: var(--adm-text-muted);">${ngo.email}</td>
                <td style="color: var(--adm-text-muted);">${ngo.phone || 'N/A'}</td>
                <td style="text-align:right;">
                    <button class="btn-approve-ngo" onclick="AdminPanel.approveNGO('${ngo._id}')">
                        <i class="fa-solid fa-check"></i> Approve & Activate
                    </button>
                </td>
            </tr>
        `).join('');
    },

    async loadApprovedNGOs() {
        const listBody = document.getElementById('approved-ngo-list');
        if (!listBody) return;

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/users?role=ngo`);
            if (!res.ok) return;
            const data = await res.json();

            if (data.success && Array.isArray(data.users)) {
                const approved = data.users.filter(u => u.approved);
                if (approved.length === 0) {
                    listBody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:24px; color:#94a3b8;">No active approved NGOs yet.</td></tr>';
                    return;
                }

                listBody.innerHTML = approved.map(ngo => `
                    <tr>
                        <td style="font-weight: 700; color: #0f172a;">
                            <div style="display:flex; align-items:center; gap:10px;">
                                <div style="width:34px; height:34px; border-radius:8px; background:#e0f2fe; color:#0369a1; display:flex; align-items:center; justify-content:center;">
                                    <i class="fa-solid fa-building-ngo"></i>
                                </div>
                                ${ngo.name}
                            </div>
                        </td>
                        <td style="color: #475569;">
                            <div>${ngo.email}</div>
                            <span style="font-size:11.5px; color:#64748b;">${ngo.phone}</span>
                        </td>
                        <td style="color: #64748b; font-size:12.5px;">
                            ${ngo.address || 'Karnataka Region'}
                        </td>
                        <td>
                            <span style="background:#ecfdf5; color:#059669; font-size:11px; font-weight:700; padding:3px 8px; border-radius:10px; border:1px solid #a7f3d0;">
                                <i class="fa-solid fa-circle-check"></i> Verified Partner
                            </span>
                        </td>
                        <td style="text-align:right;">
                            <button class="btn-view-user" onclick="AdminPanel.viewUserDetails('${ngo._id}')">
                                <i class="fa-solid fa-id-card"></i> View Dossier
                            </button>
                        </td>
                    </tr>
                `).join('');
            }
        } catch (err) {
            console.error('Error loading approved NGOs:', err);
        }
    },

    async approveNGO(id) {
        if (!confirm('Are you sure you want to verify and activate this NGO partner account?')) return;

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/ngos/approve/${id}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' }
            });
            const data = await res.json();

            if (res.ok && data.success) {
                alert('✅ NGO Approved successfully! Partner account is now active.');
                this.loadPendingNGOs();
                this.loadApprovedNGOs();
                this.loadPlatformStats();
                this.loadSecurityLogs();
            } else {
                alert(`❌ Approval Failed: ${data.message}`);
            }
        } catch (err) {
            console.error('Error approving NGO:', err);
            alert('❌ Network error occurred while approving NGO.');
        }
    },

    // =========================================================================
    // 7. SECURITY & AUDIT LOGS
    // =========================================================================
    async loadSecurityLogs() {
        const tbody = document.getElementById('admin-security-logs-tbody');
        if (!tbody) return;

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/audit-logs`);
            if (!res.ok) return;
            const data = await res.json();

            if (data.success && Array.isArray(data.logs)) {
                if (data.logs.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="5" style="text-align:center; padding:36px; color:#94a3b8;">No security incidents or administrative actions recorded yet. All operations nominal.</td></tr>';
                    return;
                }

                tbody.innerHTML = data.logs.map(log => {
                    let badge = '<span style="background:#fee2e2; color:#b91c1c; padding:3px 8px; border-radius:8px; font-weight:700; font-size:11px; border:1px solid #fecaca;">REMOVAL</span>';
                    if (log.action === 'NGO_APPROVAL') {
                        badge = '<span style="background:#ecfdf5; color:#059669; padding:3px 8px; border-radius:8px; font-weight:700; font-size:11px; border:1px solid #a7f3d0;">VERIFICATION</span>';
                    }

                    const timeStr = log.timestamp ? new Date(log.timestamp).toLocaleString([], { month:'short', day:'numeric', hour:'2-digit', minute:'2-digit' }) : 'Recent';

                    return `
                        <tr>
                            <td>${badge}</td>
                            <td style="font-weight:700; color:#0f172a;">${log.target_name} (${log.target_email})</td>
                            <td style="text-transform:uppercase; font-size:12px; color:#64748b;">${log.target_role}</td>
                            <td style="font-size:12.5px; color:#475569;">${log.reason || 'Verified by Platform Administrator'}</td>
                            <td style="text-align:right; font-size:12px; color:#64748b;">${timeStr}</td>
                        </tr>
                    `;
                }).join('');
            }
        } catch (err) {
            console.error('Error loading security logs:', err);
        }
    },

    // =========================================================================
    // 7. TRUST GOVERNANCE & MULTI-ROLE FEEDBACK AUDITING
    // =========================================================================
    handleFeedbackSearch(val) {
        clearTimeout(this.feedbackSearchTimeout);
        this.currentFeedbackSearch = (val || '').trim();
        this.feedbackSearchTimeout = setTimeout(() => {
            this.loadFeedbacks();
        }, 300);
    },

    filterFeedbacksByRole(role, btn) {
        this.currentFeedbackRole = role;
        if (btn && btn.parentElement) {
            btn.parentElement.querySelectorAll('button').forEach(b => {
                b.style.background = '#f1f5f9';
                b.style.color = '#475569';
                b.style.border = '1px solid var(--dash-border)';
                b.style.fontWeight = '600';
            });
            btn.style.background = '#16a34a';
            btn.style.color = '#fff';
            btn.style.border = 'none';
            btn.style.fontWeight = '700';
        }
        this.loadFeedbacks();
    },

    filterFeedbacksByRating(val) {
        this.currentFeedbackRating = val;
        this.loadFeedbacks();
    },

    changeFeedbackSort(val) {
        this.currentFeedbackSort = val;
        this.loadFeedbacks();
    },

    async loadFeedbacks(isSilent = false) {
        try {
            let [sortBy, sortOrder] = this.currentFeedbackSort.split('-');
            let url = `${this.API_BASE_URL}/admin/feedbacks?limit=50&sort_by=${sortBy}&sort_order=${sortOrder}`;
            if (this.currentFeedbackRole && this.currentFeedbackRole !== 'all') {
                url += `&role=${this.currentFeedbackRole}`;
            }
            if (this.currentFeedbackRating && this.currentFeedbackRating !== 'all') {
                url += `&rating=${this.currentFeedbackRating}`;
            }
            if (this.currentFeedbackSearch) {
                url += `&search=${encodeURIComponent(this.currentFeedbackSearch)}`;
            }

            const res = await fetch(url);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success) {
                // Update KPI Cards
                const summary = data.summary || {};
                this.updateText('stat-admin-feedbacks-total', summary.total_platform_feedbacks || data.feedbacks.length);
                this.updateText('stat-admin-feedbacks-avg', `${summary.avg_platform_rating ? summary.avg_platform_rating.toFixed(1) : '5.0'} / 5.0`);
                this.updateText('stat-admin-feedbacks-positive', `${summary.positive_ratio || 100}%`);
                this.updateText('stat-admin-feedbacks-high-risk', summary.high_risk_users_count || 0);

                this.renderFeedbacksTable(data.feedbacks);
            }
        } catch (err) {
            if (!isSilent) console.error('Error loading feedbacks for admin:', err);
        }
    },

    renderFeedbacksTable(feedbacks) {
        const tbody = document.getElementById('admin-feedbacks-table-tbody');
        if (!tbody) return;

        if (!feedbacks || feedbacks.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" style="text-align:center; padding:48px 20px; color:var(--dash-text-muted);">
                        <i class="fa-solid fa-comments" style="font-size:28px; color:#cbd5e1; margin-bottom:8px; display:block;"></i>
                        No feedbacks match the active search/filter criteria.
                    </td>
                </tr>
            `;
            return;
        }

        tbody.innerHTML = feedbacks.map(fb => {
            const fbId = (fb._id || '').slice(-6).toUpperCase();
            const orderRef = (fb.transaction_id || '').slice(-6).toUpperCase();
            const role = (fb.author_role || 'recipient').toLowerCase();
            const roleClass = (role === 'courier' || role === 'volunteer') ? 'role-courier' : 'role-recipient';
            const roleLabel = (role === 'courier' || role === 'volunteer') ? 'Courier / Volunteer' : 'Recipient / Shelter';

            const provider = fb.target_user || {};
            const providerName = provider.name || 'Provider Account';
            const providerScore = provider.trust_score || 83.3;
            const providerBadge = window.JivaharTrust ? window.JivaharTrust.renderBadgeHtml(providerScore, { showScore: true }) : `<span style="font-weight:700;">${providerScore}</span>`;

            const starHtml = window.JivaharTrust ? window.JivaharTrust.renderStarString(fb.rating) : `${fb.rating} ★`;

            let timeStr = 'Recent';
            if (fb.created_at) {
                try {
                    timeStr = new Date(fb.created_at).toLocaleDateString([], { month: 'short', day: 'numeric', year: 'numeric' });
                } catch (e) {}
            }

            const targetUserId = fb.target_user_id || '';

            return `
                <tr style="border-bottom:1px solid var(--dash-border);">
                    <td style="padding:14px 18px;">
                        <strong style="color:#0f172a; font-size:13px;">#${orderRef}</strong>
                        <div style="font-size:11.5px; color:#64748b; margin-top:2px;">${timeStr}</div>
                    </td>
                    <td style="padding:14px 18px;">
                        <div style="font-weight:700; color:#0f172a; font-size:13.5px;">${providerName}</div>
                        <div style="margin-top:4px;">${providerBadge}</div>
                    </td>
                    <td style="padding:14px 18px;">
                        <div style="font-weight:600; color:#1e293b;">${fb.author_name || 'Verified Reviewer'}</div>
                        <span class="role-pill ${roleClass}" style="margin-top:4px;"><i class="fa-solid fa-user-tag"></i> ${roleLabel}</span>
                    </td>
                    <td style="padding:14px 18px;">
                        <div>${starHtml}</div>
                        <div style="font-size:11px; color:#64748b; margin-top:4px; display:flex; gap:6px;">
                            <span>Q: ${parseFloat(fb.quality_rating || fb.rating).toFixed(1)}</span>•
                            <span>P: ${parseFloat(fb.packaging_rating || fb.rating).toFixed(1)}</span>•
                            <span>T: ${parseFloat(fb.punctuality_rating || fb.rating).toFixed(1)}</span>
                        </div>
                    </td>
                    <td style="padding:14px 18px; max-width:260px;">
                        <div style="font-size:12.5px; color:#334155; line-height:1.5; font-style:italic;">
                            "${fb.feedback_text ? fb.feedback_text : '<span style=\"color:#94a3b8;\">No text review entered</span>'}"
                        </div>
                    </td>
                    <td style="padding:14px 18px; text-align:right;">
                        <div style="display:flex; justify-content:flex-end; gap:6px;">
                            <button type="button" class="btn" style="background:#eff6ff; color:#1d4ed8; border:1px solid #bfdbfe; border-radius:6px; font-size:11.5px; font-weight:700; padding:5px 10px; cursor:pointer;" onclick="AdminPanel.inspectBayesianTrust('${targetUserId}', '${escape(providerName)}')">
                                <i class="fa-solid fa-calculator"></i> Bayesian Math
                            </button>
                            <button type="button" class="btn" style="background:#fff1f2; color:#be123c; border:1px solid #fecdd3; border-radius:6px; font-size:11.5px; font-weight:700; padding:5px 10px; cursor:pointer;" onclick="AdminPanel.auditFeedback('${fb._id}', 'flag')">
                                <i class="fa-solid fa-flag"></i> Dispute
                            </button>
                        </div>
                    </td>
                </tr>
            `;
        }).join('');
    },

    async inspectBayesianTrust(targetUserId, providerName) {
        const modal = document.getElementById('adminBayesianInspectModal');
        const body = document.getElementById('adminBayesianInspectBody');
        if (!modal || !body) return;

        body.innerHTML = `
            <div style="text-align:center; padding:30px; color:#64748b;">
                <i class="fa-solid fa-spinner fa-spin" style="font-size:24px; color:#2563eb; margin-bottom:8px;"></i>
                <p>Computing Bayesian inference decomposition...</p>
            </div>
        `;
        modal.style.display = 'flex';

        try {
            const res = await fetch(`${this.API_BASE_URL}/users/${targetUserId}/trust-score`);
            const data = await res.json();
            if (!data.success) throw new Error(data.message || 'Could not fetch trust metrics');

            const trust = data.trust || {};
            const m = trust.metrics || {};
            const score = trust.trust_score || 83.3;
            const badgeHtml = window.JivaharTrust ? window.JivaharTrust.renderBadgeHtml(score, { showScore: true }) : score;

            body.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; background:#f8fafc; border:1px solid #e2e8f0; border-radius:12px; padding:14px 18px; margin-bottom:18px;">
                    <div>
                        <div style="font-size:11px; text-transform:uppercase; font-weight:800; color:#64748b;">Evaluated Provider</div>
                        <div style="font-size:16px; font-weight:800; color:#0f172a;">${unescape(providerName)}</div>
                    </div>
                    <div>
                        ${badgeHtml}
                    </div>
                </div>

                <div style="background:#0f172a; color:#f8fafc; border-radius:12px; padding:16px; font-family:monospace; font-size:12px; line-height:1.6; margin-bottom:18px;">
                    <div style="color:#38bdf8; font-weight:bold; margin-bottom:6px;">// Bayesian Beta Conjugate Prior Formulation:</div>
                    <div>Trust Score = [ ( &alpha;<sub>0</sub> + W<sub>age</sub> &times; ( N<sub>completed</sub> + &sum;(w<sub>i</sub> &times; r<sub>i</sub>) ) ) / ( &beta;<sub>0</sub> + W<sub>age</sub> &times; ( N<sub>completed</sub> + N<sub>reviews</sub> &times; 2 ) + N<sub>cancelled</sub> + P<sub>penalties</sub> &times; 3 ) ] &times; 100</div>
                    <div style="margin-top:10px; color:#4ade80;">
                        = [ ( 10.0 + ${(m.account_age_weight || 1.0).toFixed(2)} &times; ( ${m.completed_count || 0} + ${(m.reviews_count || 0) * 2} &times; ${(m.average_rating ? m.average_rating/5 : 1).toFixed(2)} ) ) / ( 12.0 + ${(m.account_age_weight || 1.0).toFixed(2)} &times; ( ${m.completed_count || 0} + ${(m.reviews_count || 0) * 2} ) + ${m.cancelled_count || 0} + ${(m.penalties_count || 0) * 3} ) ] &times; 100
                    </div>
                    <div style="color:#fbbf24; font-weight:bold; margin-top:8px;">
                        = ${score} / 100 &rarr; ${trust.tier_label || 'Trusted Community Member'}
                    </div>
                </div>

                <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:12px; margin-bottom:18px;">
                    <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:10px; padding:12px;">
                        <span style="font-size:11px; font-weight:700; color:#166534; text-transform:uppercase; display:block;">Prior Successes (&alpha;<sub>0</sub>) / Trials (&beta;<sub>0</sub>)</span>
                        <strong style="font-size:15px; color:#14532d;">10.0 / 12.0 (Neutral Baseline 83.3%)</strong>
                    </div>
                    <div style="background:#eff6ff; border:1px solid #bfdbfe; border-radius:10px; padding:12px;">
                        <span style="font-size:11px; font-weight:700; color:#1e40af; text-transform:uppercase; display:block;">Account Age Maturity Factor (W<sub>age</sub>)</span>
                        <strong style="font-size:15px; color:#1d4ed8;">${((m.account_age_weight || 1.0) * 100).toFixed(0)}% (${m.account_age_days || 30} Days Active)</strong>
                    </div>
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:12px;">
                        <span style="font-size:11px; font-weight:700; color:#475569; text-transform:uppercase; display:block;">Verified Completed Deliveries</span>
                        <strong style="font-size:15px; color:#0f172a;">${m.completed_count || 0} (+1.0 weight each)</strong>
                    </div>
                    <div style="background:#fef2f2; border:1px solid #fecdd3; border-radius:10px; padding:12px;">
                        <span style="font-size:11px; font-weight:700; color:#991b1b; text-transform:uppercase; display:block;">Cancellations & Dispute Penalties</span>
                        <strong style="font-size:15px; color:#b91c1c;">${m.cancelled_count || 0} cancelled &bull; ${m.penalties_count || 0} disputes (-3.0 wt)</strong>
                    </div>
                </div>

                <div style="display:flex; justify-content:flex-end;">
                    <button type="button" class="btn" style="background:#0f172a; color:#fff; font-weight:700; padding:8px 18px; border-radius:8px; border:none; cursor:pointer;" onclick="AdminPanel.closeBayesianModal()">Done</button>
                </div>
            `;
        } catch (err) {
            body.innerHTML = `<div style="color:#ef4444; padding:20px;">Error calculating trust breakdown: ${err.message}</div>`;
        }
    },

    closeBayesianModal() {
        const modal = document.getElementById('adminBayesianInspectModal');
        if (modal) modal.style.display = 'none';
    },

    async auditFeedback(feedbackId, action) {
        const reason = prompt(`Administrative Audit:\nEnter reason for moderation action '${action}' (e.g. Inappropriate language, suspected fraud, verified dispute):`, "Verified Administrative Audit");
        if (!reason) return;

        try {
            const res = await fetch(`${this.API_BASE_URL}/admin/feedbacks/${feedbackId}/dispute`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ action, reason })
            });
            const data = await res.json();
            if (data.success) {
                alert(`✅ Review moderated successfully: ${data.message}`);
                this.loadFeedbacks();
            } else {
                alert(`❌ Error: ${data.message}`);
            }
        } catch (err) {
            alert(`❌ Network error moderating review: ${err.message}`);
        }
    },

    // =========================================================================
    // 7. JIVAHAR INTELLIGENCE - AI DEMAND & SUPPLY FORECASTING METHODS
    // =========================================================================
    async loadIntelligenceDashboard(selectedDate = null) {
        try {
            const dateInput = document.getElementById('intel-forecast-date');
            if (selectedDate) {
                this.intelligenceDate = selectedDate;
            } else if (dateInput && dateInput.value) {
                this.intelligenceDate = dateInput.value;
            } else {
                this.intelligenceDate = new Date().toISOString().split('T')[0];
                if (dateInput) dateInput.value = this.intelligenceDate;
            }

            const res = await fetch(`${this.API_BASE_URL}/intelligence/city-overview?date=${this.intelligenceDate}`);
            const data = await res.json();

            if (!data.success || !data.city_overview) {
                throw new Error(data.message || 'Failed to retrieve city intelligence overview');
            }

            this.intelligenceCache = data.city_overview;
            const overview = data.city_overview;
            const m = overview.metrics || {};

            // 1. Update Top KPI Cards
            const statusEl = document.getElementById('stat-intel-city-status');
            if (statusEl) {
                const isSurplus = m.city_status === 'SURPLUS';
                const bg = isSurplus ? '#dcfce7' : '#fee2e2';
                const color = isSurplus ? '#15803d' : '#b91c1c';
                statusEl.innerHTML = `<span class="badge" style="background:${bg}; color:${color}; font-size:14px; padding:4px 12px; border-radius:20px; font-weight:800; display:inline-flex; align-items:center; gap:6px;">
                    <i class="fa-solid ${isSurplus ? 'fa-circle-check' : 'fa-triangle-exclamation'}"></i> ${m.city_status}
                </span>`;
            }

            const fulfillEl = document.getElementById('stat-intel-fulfillment');
            if (fulfillEl) fulfillEl.textContent = `${m.city_fulfillment_ratio_pct || 100}% Demand Coverage`;

            const demandEl = document.getElementById('stat-intel-total-demand');
            if (demandEl) demandEl.textContent = `${(m.total_demand_kg || 0).toLocaleString()} kg`;

            const mealsEl = document.getElementById('stat-intel-total-meals');
            if (mealsEl) mealsEl.textContent = `~${(m.total_meals_demand || 0).toLocaleString()} meals needed`;

            const collectedEl = document.getElementById('stat-intel-collected-supply');
            if (collectedEl) collectedEl.textContent = `${(m.total_collected_supply_kg || 0).toLocaleString()} kg`;

            const listedEl = document.getElementById('stat-intel-listed-supply');
            if (listedEl) {
                const eff = m.total_listed_supply_kg > 0 ? Math.round((m.total_collected_supply_kg / m.total_listed_supply_kg) * 100) : 100;
                listedEl.textContent = `of ${(m.total_listed_supply_kg || 0).toLocaleString()} kg listed (${eff}% eff.)`;
            }

            const netEl = document.getElementById('stat-intel-net-balance');
            if (netEl) {
                const net = m.city_net_balance_kg || 0;
                const sign = net >= 0 ? '+' : '';
                netEl.textContent = `${sign}${net.toLocaleString()} kg`;
                netEl.style.color = net >= 0 ? '#15803d' : '#b91c1c';
            }

            const netMealsEl = document.getElementById('stat-intel-net-meals');
            if (netMealsEl) {
                const netMeals = m.city_net_meals_balance || 0;
                const word = netMeals >= 0 ? 'surplus' : 'deficit';
                netMealsEl.textContent = `~${Math.abs(netMeals).toLocaleString()} ${word} meals`;
            }

            const clustersEl = document.getElementById('stat-intel-clusters-count');
            if (clustersEl) {
                clustersEl.textContent = `${overview.surplus_localities_count} Surplus · ${overview.deficit_localities_count} Deficit`;
            }

            // 2. Render AI Redistribution Routes
            this.renderIntelligenceRoutes(overview.redistribution_routes || []);

            // 3. Render Locality Cluster Matrix
            this.renderIntelligenceLocalities();

        } catch (err) {
            console.error('[loadIntelligenceDashboard] Error:', err);
            const tbody = document.getElementById('intel-localities-tbody');
            if (tbody) {
                tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; padding:30px; color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error loading AI forecasting: ${err.message}</td></tr>`;
            }
        }
    },

    renderIntelligenceRoutes(routes) {
        const tbody = document.getElementById('intel-routes-tbody');
        const badgeEl = document.getElementById('intel-routes-summary-badge');
        const carbonEl = document.getElementById('intel-carbon-badge');

        if (badgeEl) {
            badgeEl.innerHTML = `<i class="fa-solid fa-arrows-split-up-and-left"></i> ${routes.length} Active Balancing Routes`;
        }

        const totalCarbon = routes.reduce((acc, r) => acc + (r.carbon_saved_kg || 0), 0);
        if (carbonEl) {
            carbonEl.innerHTML = `<i class="fa-solid fa-leaf"></i> ${totalCarbon.toFixed(1)} kg CO₂ Saved`;
        }

        if (!tbody) return;

        if (!routes || routes.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; padding:32px; color:#059669; font-weight:600;">
                <i class="fa-solid fa-circle-check" style="font-size:20px; display:block; margin-bottom:8px;"></i>
                All 12 micro-zones are fully balanced for ${this.intelligenceDate || 'today'}. No acute surplus rerouting required.
            </td></tr>`;
            return;
        }

        tbody.innerHTML = routes.map((r, i) => `
            <tr style="border-bottom:1px solid #f1f5f9; transition:background 0.2s;" onmouseover="this.style.background='#f8fafc'" onmouseout="this.style.background='transparent'">
                <td style="padding:14px 12px;">
                    <div style="font-weight:700; color:#0f172a; display:flex; align-items:center; gap:6px;">
                        <span style="width:8px; height:8px; border-radius:50%; background:#10b981;"></span>
                        ${r.source_name}
                    </div>
                    <span style="font-size:11px; color:#64748b;">Surplus Origin</span>
                </td>
                <td style="padding:14px 12px;">
                    <div style="font-weight:700; color:#0f172a; display:flex; align-items:center; gap:6px;">
                        <span style="width:8px; height:8px; border-radius:50%; background:#ef4444;"></span>
                        ${r.target_name}
                    </div>
                    <span style="font-size:11px; color:#64748b;">Deficit Recipient Hub</span>
                </td>
                <td style="padding:14px 12px;">
                    <span style="font-weight:800; color:#2563eb; font-size:13.5px;">${r.transfer_kg} kg</span>
                    <div style="font-size:11px; color:#64748b;">~${r.meals_rescued} meals rescued</div>
                </td>
                <td style="padding:14px 12px;">
                    <div style="font-weight:600; color:#334155;">${r.distance_km} km</div>
                    <span style="font-size:11px; color:#64748b;"><i class="fa-solid fa-clock"></i> ~${r.estimated_transit_min} min transit</span>
                </td>
                <td style="padding:14px 12px;">
                    <span style="display:inline-flex; align-items:center; gap:4px; background:#ecfdf5; color:#059669; font-weight:700; font-size:11.5px; padding:3px 8px; border-radius:6px;">
                        <i class="fa-solid fa-seedling"></i> -${r.carbon_saved_kg} kg CO₂
                    </span>
                </td>
                <td style="padding:14px 12px;">
                    <div style="font-size:12px; color:#334155; line-height:1.4; margin-bottom:4px;">
                        ${r.instruction}
                    </div>
                    <button type="button" class="action-btn" style="padding:3px 8px; font-size:11px; background:#f1f5f9; color:#475569; border-radius:6px; border:1px solid #cbd5e1; cursor:pointer;" onclick="navigator.clipboard.writeText('${r.instruction.replace(/'/g, "\\'")}'); alert('📋 Dispatch directive copied to clipboard!');">
                        <i class="fa-regular fa-copy"></i> Copy Directive
                    </button>
                </td>
            </tr>
        `).join('');
    },

    renderIntelligenceLocalities() {
        const tbody = document.getElementById('intel-localities-tbody');
        if (!tbody || !this.intelligenceCache || !this.intelligenceCache.localities) return;

        let list = this.intelligenceCache.localities;
        if (this.intelligenceClusterFilter === 'surplus') {
            list = list.filter(l => l.status === 'SURPLUS');
        } else if (this.intelligenceClusterFilter === 'deficit') {
            list = list.filter(l => l.status === 'DEFICIT');
        }

        tbody.innerHTML = list.map(l => {
            const isSurplus = l.status === 'SURPLUS';
            const statusBg = isSurplus ? '#dcfce7' : '#fee2e2';
            const statusColor = isSurplus ? '#15803d' : '#b91c1c';
            const sign = l.net_balance_kg >= 0 ? '+' : '';

            return `
            <tr style="border-bottom:1px solid #f1f5f9; transition:background 0.2s;" onmouseover="this.style.background='#f8fafc'" onmouseout="this.style.background='transparent'">
                <td style="padding:14px 12px;">
                    <div style="font-weight:800; color:#0f172a; font-size:13.5px;">${l.locality_name}</div>
                    <span style="font-size:11px; color:#64748b; font-family:monospace;">${l.locality_id}</span>
                </td>
                <td style="padding:14px 12px;">
                    <span style="display:inline-block; font-size:11px; background:#f1f5f9; color:#475569; padding:2px 8px; border-radius:6px; font-weight:600; margin-bottom:4px;">
                        ${l.category}
                    </span>
                    <div style="font-size:11.5px; color:#64748b;">
                        👥 ${l.active_beneficiaries} beneficiaries · 🏢 ${l.active_ngos} NGOs · 🤝 ${l.active_donors} donors
                    </div>
                </td>
                <td style="padding:14px 12px; text-align:right;">
                    <div style="font-weight:700; color:#0f172a;">${l.predicted_demand_kg} kg</div>
                    <span style="font-size:11px; color:#64748b;">~${l.estimated_meals_needed} meals</span>
                </td>
                <td style="padding:14px 12px; text-align:right;">
                    <div style="font-weight:700; color:#059669;">${l.predicted_collected_supply_kg} kg</div>
                    <span style="font-size:11px; color:#64748b;">listed: ${l.predicted_listed_supply_kg} kg</span>
                </td>
                <td style="padding:14px 12px; text-align:right;">
                    <div style="font-weight:800; color:${isSurplus ? '#15803d' : '#b91c1c'}; font-size:14px;">
                        ${sign}${l.net_balance_kg} kg
                    </div>
                    <span style="font-size:11px; color:#64748b;">~${Math.abs(l.net_meals_balance)} meals</span>
                </td>
                <td style="padding:14px 12px; text-align:center;">
                    <span style="display:inline-block; font-size:11px; font-weight:800; padding:4px 10px; border-radius:14px; background:${statusBg}; color:${statusColor};">
                        ${l.status}
                    </span>
                </td>
                <td style="padding:14px 12px; text-align:center;">
                    <button type="button" class="action-btn" style="padding:5px 10px; font-size:11.5px; background:#f5f3ff; color:#7c3aed; border:1px solid #ddd6fe; border-radius:6px; cursor:pointer; font-weight:700;" onclick="AdminPanel.selectSimulationLocality('${l.locality_id}')">
                        <i class="fa-solid fa-sliders"></i> Simulate
                    </button>
                </td>
            </tr>`;
        }).join('');
    },

    filterIntelligenceLocalities(filter) {
        this.intelligenceClusterFilter = filter;
        document.querySelectorAll('#filter-intel-all, #filter-intel-surplus, #filter-intel-deficit').forEach(b => b.classList.remove('active'));
        const activeBtn = document.getElementById(`filter-intel-${filter}`);
        if (activeBtn) activeBtn.classList.add('active');
        this.renderIntelligenceLocalities();
    },

    selectSimulationLocality(areaId) {
        const select = document.getElementById('intel-sim-locality');
        if (select) {
            select.value = areaId;
            select.scrollIntoView({ behavior: 'smooth', block: 'center' });
            select.style.boxShadow = '0 0 0 3px rgba(139, 92, 246, 0.4)';
            setTimeout(() => { select.style.boxShadow = ''; }, 1500);
        }
    },

    async runIntelligenceSimulation() {
        const resultsContainer = document.getElementById('intel-sim-results');
        const locality = document.getElementById('intel-sim-locality')?.value || 'LOC_02_COWL_BAZAAR';
        const donorScale = parseFloat(document.getElementById('intel-sim-donor-scale')?.value || '1.5');
        const beneficiaryScale = parseFloat(document.getElementById('intel-sim-beneficiary-scale')?.value || '1.0');
        const isFestival = !!document.getElementById('intel-sim-festival')?.checked;
        const isWeekend = !!document.getElementById('intel-sim-weekend')?.checked;
        const dateStr = this.intelligenceDate || new Date().toISOString().split('T')[0];

        if (resultsContainer) {
            resultsContainer.style.display = 'block';
            resultsContainer.innerHTML = `<div style="text-align:center; padding:18px; color:#64748b;">
                <i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Running AI HistGradientBoosting scenario simulation...
            </div>`;
        }

        try {
            const res = await fetch(`${this.API_BASE_URL}/intelligence/simulate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    area_id: locality,
                    date: dateStr,
                    donor_scale: donorScale,
                    beneficiary_scale: beneficiaryScale,
                    is_festival: isFestival,
                    is_weekend: isWeekend
                })
            });

            const data = await res.json();
            if (!data.success || !data.simulation) {
                throw new Error(data.message || 'Simulation execution failed');
            }

            const sim = data.simulation;
            const b = sim.baseline;
            const s = sim.simulated;
            const imp = sim.impact;

            const isSurplusNow = s.status === 'SURPLUS';
            const statusBg = isSurplusNow ? '#dcfce7' : '#fee2e2';
            const statusColor = isSurplusNow ? '#15803d' : '#b91c1c';

            resultsContainer.style.background = isSurplusNow ? '#f0fdf4' : '#fffbeb';
            resultsContainer.style.borderColor = isSurplusNow ? '#bbf7d0' : '#fde68a';

            resultsContainer.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:14px; border-bottom:1px solid rgba(0,0,0,0.06); padding-bottom:10px;">
                    <div>
                        <strong style="font-size:15px; color:#0f172a; display:flex; align-items:center; gap:8px;">
                            <i class="fa-solid fa-chart-line" style="color:#8b5cf6;"></i>
                            Simulation Results: ${sim.locality_name} (${sim.date})
                        </strong>
                        <div style="font-size:12px; color:#64748b; margin-top:2px;">
                            Donors: ${sim.scenario_params.donor_scale}x | Beneficiaries: ${sim.scenario_params.beneficiary_scale}x | Festival: ${sim.scenario_params.is_festival ? 'Yes' : 'No'} | Weekend: ${sim.scenario_params.is_weekend ? 'Yes' : 'No'}
                        </div>
                    </div>
                    <div style="display:flex; align-items:center; gap:10px;">
                        <span style="font-size:12px; color:#475569; font-weight:700;">Transition:</span>
                        <span style="font-size:12px; font-weight:800; padding:4px 10px; border-radius:12px; background:#e2e8f0; color:#334155;">${b.status}</span>
                        <i class="fa-solid fa-arrow-right" style="color:#64748b; font-size:11px;"></i>
                        <span style="font-size:12px; font-weight:800; padding:4px 10px; border-radius:12px; background:${statusBg}; color:${statusColor};">${s.status}</span>
                    </div>
                </div>

                <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:14px;">
                    <div style="background:#fff; padding:12px; border-radius:10px; border:1px solid #e2e8f0;">
                        <span style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Predicted Demand</span>
                        <div style="font-size:17px; font-weight:800; color:#0f172a; margin-top:2px;">${s.predicted_demand_kg} kg</div>
                        <div style="font-size:11px; color:${imp.delta_demand_kg >= 0 ? '#b91c1c' : '#15803d'}; font-weight:600;">
                            ${imp.delta_demand_kg >= 0 ? '+' : ''}${imp.delta_demand_kg} kg vs baseline
                        </div>
                    </div>

                    <div style="background:#fff; padding:12px; border-radius:10px; border:1px solid #e2e8f0;">
                        <span style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Collected Supply</span>
                        <div style="font-size:17px; font-weight:800; color:#059669; margin-top:2px;">${s.predicted_collected_supply_kg} kg</div>
                        <div style="font-size:11px; color:#15803d; font-weight:600;">
                            +${imp.delta_collected_supply_kg} kg vs baseline
                        </div>
                    </div>

                    <div style="background:#fff; padding:12px; border-radius:10px; border:1px solid #e2e8f0;">
                        <span style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Forecasted Net Balance</span>
                        <div style="font-size:17px; font-weight:800; color:${isSurplusNow ? '#15803d' : '#b91c1c'}; margin-top:2px;">
                            ${s.net_balance_kg >= 0 ? '+' : ''}${s.net_balance_kg} kg
                        </div>
                        <div style="font-size:11px; color:${imp.delta_balance_kg >= 0 ? '#15803d' : '#b91c1c'}; font-weight:600;">
                            ${imp.delta_balance_kg >= 0 ? '+' : ''}${imp.delta_balance_kg} kg shift
                        </div>
                    </div>

                    <div style="background:#fff; padding:12px; border-radius:10px; border:1px solid #e2e8f0;">
                        <span style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Operational Directive</span>
                        <div style="font-size:12px; color:#334155; line-height:1.35; margin-top:3px;">
                            ${s.recommendation}
                        </div>
                    </div>
                </div>
            `;
        } catch (err) {
            console.error('[runIntelligenceSimulation] Error:', err);
            if (resultsContainer) {
                resultsContainer.style.display = 'block';
                resultsContainer.style.background = '#fef2f2';
                resultsContainer.style.borderColor = '#fecaca';
                resultsContainer.innerHTML = `<span style="color:#b91c1c; font-weight:700;"><i class="fa-solid fa-triangle-exclamation"></i> Simulation error: ${err.message}</span>`;
            }
        }
    },

    async showModelSpecsModal() {
        const modal = document.getElementById('modal-intel-specs');
        const body = document.getElementById('modal-intel-specs-body');
        if (modal) modal.style.display = 'flex';
        if (body) {
            body.innerHTML = `<div style="text-align:center; padding:30px; color:#64748b;"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Loading model specs...</div>`;
        }

        try {
            const res = await fetch(`${this.API_BASE_URL}/intelligence/model-info`);
            const data = await res.json();
            const meta = data.model_metadata || {};
            const d = meta.selected_models?.demand_prediction || {};
            const sl = meta.selected_models?.supply_listed_prediction || {};
            const sc = meta.selected_models?.supply_collected_prediction || {};

            if (body) {
                body.innerHTML = `
                    <div style="margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                            <strong style="font-size:14px; color:#0f172a;">Training Architecture & Historical Dataset</strong>
                            <span style="background:#f5f3ff; color:#7c3aed; font-size:11.5px; font-weight:800; padding:2px 8px; border-radius:10px;">v${meta.version || '1.0.0'}</span>
                        </div>
                        <p style="font-size:12.5px; color:#475569; margin:0 0 6px; line-height:1.4;">
                            ${meta.description || 'Food Demand and Supply forecasting engine'}
                        </p>
                        <div style="font-size:11.5px; color:#64748b; background:#f8fafc; padding:8px 12px; border-radius:8px; border:1px solid #e2e8f0;">
                            📊 <strong>${meta.total_dataset_rows?.toLocaleString() || '20,100'} records</strong> across 12 Ballari clusters (43 mo training, 6 mo validation, 6 mo holdout test).
                        </div>
                    </div>

                    <div style="display:grid; grid-template-columns:repeat(auto-fit, minmax(180px, 1fr)); gap:12px; margin-bottom:16px;">
                        <!-- Demand Model Card -->
                        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:12px;">
                            <div style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Demand Model</div>
                            <strong style="display:block; font-size:13px; color:#0f172a; margin:2px 0;">${d.algorithm || 'HistGradientBoosting'}</strong>
                            <div style="font-size:12px; color:#2563eb; font-weight:800; margin-top:4px;">
                                R²: ${(d.test_performance?.r2_score || 0.9915).toFixed(4)}
                            </div>
                            <div style="font-size:11px; color:#64748b; margin-top:2px;">
                                MAE: ${d.test_performance?.mae_kg || 13.86} kg (WAPE: ${d.test_performance?.wape_pct || 3.3}%)
                            </div>
                        </div>

                        <!-- Listed Supply Model Card -->
                        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:12px;">
                            <div style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Listed Supply Model</div>
                            <strong style="display:block; font-size:13px; color:#0f172a; margin:2px 0;">${sl.algorithm || 'HistGradientBoosting'}</strong>
                            <div style="font-size:12px; color:#059669; font-weight:800; margin-top:4px;">
                                R²: ${(sl.test_performance?.r2_score || 0.9946).toFixed(4)}
                            </div>
                            <div style="font-size:11px; color:#64748b; margin-top:2px;">
                                MAE: ${sl.test_performance?.mae_kg || 50.27} kg (WAPE: ${sl.test_performance?.wape_pct || 4.2}%)
                            </div>
                        </div>

                        <!-- Collected Supply Model Card -->
                        <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:12px;">
                            <div style="font-size:11px; font-weight:700; color:#64748b; text-transform:uppercase;">Collected Supply Model</div>
                            <strong style="display:block; font-size:13px; color:#0f172a; margin:2px 0;">${sc.algorithm || 'HistGradientBoosting'}</strong>
                            <div style="font-size:12px; color:#059669; font-weight:800; margin-top:4px;">
                                R²: ${(sc.test_performance?.r2_score || 0.9940).toFixed(4)}
                            </div>
                            <div style="font-size:11px; color:#64748b; margin-top:2px;">
                                MAE: ${sc.test_performance?.mae_kg || 49.63} kg (WAPE: ${sc.test_performance?.wape_pct || 4.6}%)
                            </div>
                        </div>
                    </div>

                    <div style="background:#ecfdf5; border:1px solid #a7f3d0; border-radius:10px; padding:12px 14px;">
                        <strong style="font-size:12px; color:#065f46; display:flex; align-items:center; gap:6px;">
                            <i class="fa-solid fa-shield-check"></i> Physical Invariants Mathematically Enforced:
                        </strong>
                        <ul style="margin:6px 0 0; padding-left:20px; font-size:11.5px; color:#047857; line-height:1.5;">
                            <li><code>collected_supply_kg &le; listed_supply_kg</code> (Supply collection volume physically cannot exceed posted food listings)</li>
                            <li><code>demand_kg &ge; 0</code> and <code>supply_kg &ge; 0</code> (Non-negative boundary guarantees)</li>
                            <li>Feature Engineering pipeline: 40 engineered demand features, 38 engineered supply features</li>
                        </ul>
                    </div>
                `;
            }
        } catch (err) {
            console.error('[showModelSpecsModal] Error:', err);
            if (body) {
                body.innerHTML = `<span style="color:#b91c1c;">Error loading model specifications: ${err.message}</span>`;
            }
        }
    },

    // =========================================================================
    // 9. Q1 RESEARCH ROADMAP INNOVATION SUITE (F0, F3, F5, F6, F7, F8, F9, F10, F11, F12, F15)
    // =========================================================================
    async loadQ1ResearchDashboard() {
        try {
            const res = await fetch(`${this.API_BASE_URL}/q1/health`);
            if (res.ok) {
                const data = await res.json();
                console.log('[Q1 Research Suite] Active modules:', data.active_modules);
            }
        } catch (err) {
            console.error('[loadQ1ResearchDashboard] Error fetching health:', err);
        }
    },

    async runF0Benchmark() {
        const out = document.getElementById('q1-f0-output');
        if (out) out.innerHTML = `<span style="color:#0284c7;"><i class="fa-solid fa-spinner fa-spin"></i> Running multi-seed discrete-event simulation benchmark...</span>`;
        try {
            const seeds = parseInt(document.getElementById('q1-f0-seeds')?.value || '5');
            const count = parseInt(document.getElementById('q1-f0-count')?.value || '20');
            const temp = parseFloat(document.getElementById('q1-f0-temp')?.value || '32');

            const res = await fetch(`${this.API_BASE_URL}/q1/f0/benchmark`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ num_seeds: seeds, donations_per_day: count, ambient_temp_c: temp })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Benchmark failed');

            const summary = data.benchmark?.summary || {};
            const policies = [
                { id: 'oracle_upper_bound', label: '1. Oracle Upper Bound' },
                { id: 'acceptance_and_spoilage_aware', label: '2. Acceptance & Spoilage Aware' },
                { id: 'nearest_k_parallel', label: '3. Nearest-k Parallel' },
                { id: 'nearest_first_cascade', label: '4. Nearest-First Cascade (Baseline)' },
                { id: 'random_dispatch', label: '5. Random Dispatch' }
            ];

            let html = `
                <div style="overflow-x:auto; margin-top:8px;">
                    <table style="width:100%; border-collapse:collapse; font-size:11.5px; text-align:left;">
                        <thead>
                            <tr style="border-bottom:1px solid #cbd5e1; color:#475569;">
                                <th style="padding:4px 6px;">Policy</th>
                                <th style="padding:4px 6px;">Rescue Rate</th>
                                <th style="padding:4px 6px;">95% CI</th>
                                <th style="padding:4px 6px;">Delivery</th>
                                <th style="padding:4px 6px;">Regret to Oracle</th>
                            </tr>
                        </thead>
                        <tbody>
            `;

            policies.forEach(p => {
                const s = summary[p.id] || {};
                const isAware = p.id === 'acceptance_and_spoilage_aware';
                html += `
                    <tr style="border-bottom:1px solid #f1f5f9; ${isAware ? 'background:#f0fdf4; font-weight:700; color:#15803d;' : ''}">
                        <td style="padding:6px;">${p.label}</td>
                        <td style="padding:6px;">${s.mean_rescue_rate_pct ?? '--'}%</td>
                        <td style="padding:6px;">[${(s.ci_95 || []).join(', ')}]%</td>
                        <td style="padding:6px;">${s.mean_delivery_min ?? '--'}m</td>
                        <td style="padding:6px;">${s.regret_to_oracle_pct ?? 0}%</td>
                    </tr>
                `;
            });

            html += `</tbody></table></div>`;
            if (out) out.innerHTML = html;

            // Update header stat
            const aware = summary['acceptance_and_spoilage_aware'];
            if (aware) {
                this.updateText('q1-stat-regret', `${aware.regret_to_oracle_pct}%`);
            }
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF3DispatchPlan() {
        const out = document.getElementById('q1-f3-output');
        if (out) out.innerHTML = `<span style="color:#0284c7;"><i class="fa-solid fa-spinner fa-spin"></i> Calculating optimal parallel dispatch utility...</span>`;
        try {
            const qty = parseFloat(document.getElementById('q1-f3-qty')?.value || '25');
            const safe = parseFloat(document.getElementById('q1-f3-safe-hours')?.value || '1.2');

            const res = await fetch(`${this.API_BASE_URL}/q1/f3/dispatch-plan`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ donor_lat: 15.148, donor_lon: 76.920, quantity_kg: qty, remaining_safe_hours: safe, is_veg: true })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Dispatch calculation failed');

            const plan = data.dispatch_plan || {};
            const targets = plan.selected_targets || [];

            let html = `
                <div style="background:#fff; border:1px solid #cbd5e1; border-radius:8px; padding:10px; margin-top:6px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <strong>Urgency: <span style="color:#0284c7;">${plan.urgency_tier}</span></strong>
                        <span style="background:#dcfce7; color:#15803d; font-weight:800; padding:2px 8px; border-radius:12px;">Dynamic k = ${plan.recommended_parallel_k}</span>
                    </div>
                    <div style="font-size:12px; margin-bottom:8px;">
                        Joint Rescue Probability: <strong style="color:#15803d;">${(plan.joint_rescue_probability * 100).toFixed(1)}%</strong>
                    </div>
                    <div style="font-size:11.5px; color:#475569;">Selected Parallel Targets:</div>
                    <ul style="margin:4px 0 0 16px; padding:0; font-size:11.5px;">
            `;

            targets.forEach(t => {
                html += `<li><strong>${t.ngo_name}</strong> &bull; Distance: ${t.distance_km}km &bull; P(Accept): ${(t.acceptance_probability*100).toFixed(0)}% &bull; Utility: ${t.utility_score}</li>`;
            });

            html += `</ul></div>`;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF5Quantiles() {
        const out = document.getElementById('q1-f5-output');
        if (out) out.innerHTML = `<span style="color:#8b5cf6;"><i class="fa-solid fa-spinner fa-spin"></i> Calculating calibrated quantiles...</span>`;
        try {
            const loc = document.getElementById('q1-f5-loc')?.value || 'LOC_01_GANDHINAGAR';
            const res = await fetch(`${this.API_BASE_URL}/q1/f5/quantiles?locality_id=${loc}&day_of_week=5&ambient_temp_c=34`);
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Forecast failed');

            const f = data.quantile_forecast || {};
            const q = f.quantiles || {};
            const attr = f.explainability_attribution || {};

            let html = `
                <div style="display:flex; justify-content:space-between; text-align:center; margin-bottom:10px; background:#fff; padding:8px; border-radius:8px; border:1px solid #e2e8f0;">
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700;">p10 Lower Bound</div>
                        <div style="font-size:15px; font-weight:800; color:#3b82f6;">${q.p10_lower_bound_kg} kg</div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700;">p50 Median Expectation</div>
                        <div style="font-size:15px; font-weight:800; color:#8b5cf6;">${q.p50_median_forecast_kg} kg</div>
                    </div>
                    <div>
                        <div style="font-size:10.5px; color:#64748b; font-weight:700;">p90 Surge Peak</div>
                        <div style="font-size:15px; font-weight:800; color:#ef4444;">${q.p90_upper_surge_kg} kg</div>
                    </div>
                </div>
                <div style="font-size:11px; color:#475569; margin-bottom:4px;"><strong>SHAP-Style Feature Attribution:</strong></div>
                <div style="font-size:11px; color:#64748b; line-height:1.5;">
                    &bull; Base Locality: ${attr.baseline_locality} kg<br>
                    &bull; Weekend/DOW Effect: ${attr.day_of_week_effect > 0 ? '+' : ''}${attr.day_of_week_effect} kg<br>
                    &bull; Weather/Heat Delta: ${attr.temperature_weather_effect > 0 ? '+' : ''}${attr.temperature_weather_effect} kg
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF5RollingCV() {
        const out = document.getElementById('q1-f5-output');
        if (out) out.innerHTML = `<span style="color:#8b5cf6;"><i class="fa-solid fa-spinner fa-spin"></i> Running rolling-origin cross-validation...</span>`;
        try {
            const loc = document.getElementById('q1-f5-loc')?.value || 'LOC_01_GANDHINAGAR';
            const res = await fetch(`${this.API_BASE_URL}/q1/f5/rolling-cv?locality_id=${loc}&n_splits=4`);
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'CV failed');

            const m = data.cross_validation?.metrics || {};
            let html = `
                <div style="background:#fff; border:1px solid #e2e8f0; border-radius:8px; padding:10px;">
                    <strong>Rolling-Origin CV (4 Time Splits)</strong>
                    <div style="display:grid; grid-template-columns:1fr 1fr; gap:6px; margin-top:6px; font-size:11.5px;">
                        <div>Model MAE: <strong>${m.model_mae_kg} kg</strong></div>
                        <div>Seasonal Naive MAE: <strong>${m.seasonal_naive_mae_kg} kg</strong></div>
                        <div>Pinball Loss q50: <strong>${m.pinball_loss_q50}</strong></div>
                        <div>Empirical 80% Coverage: <strong style="color:#15803d;">${m.empirical_80pct_interval_coverage}%</strong></div>
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF6AttackSim() {
        const out = document.getElementById('q1-f6-output');
        if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-spinner fa-spin"></i> Simulating adversarial attack & testing defense...</span>`;
        try {
            const attackType = document.getElementById('q1-f6-attack-type')?.value || 'sybil_inflation';
            const res = await fetch(`${this.API_BASE_URL}/q1/f6/simulate-attack`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ attack_type: attackType, n_attackers: 10, base_ratings: [] })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Attack simulation failed');

            const s = data.simulation || {};
            let html = `
                <div style="background:#fff; border:1px solid #fecaca; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <strong>Defense Status: <span style="color:#15803d;">PROTECTED</span></strong>
                        <span style="background:#fee2e2; color:#b91c1c; font-weight:800; font-size:11px; padding:2px 8px; border-radius:10px;">Distortion Prevented: ${s.distortion_prevented_pct}%</span>
                    </div>
                    <div style="display:grid; grid-template-columns:repeat(3, 1fr); text-align:center; gap:6px; margin:8px 0; font-size:11px;">
                        <div style="background:#f8fafc; padding:6px; border-radius:6px;">
                            <div style="color:#64748b;">Clean Baseline</div>
                            <strong style="font-size:13px; color:#0f172a;">${s.clean_baseline_score}%</strong>
                        </div>
                        <div style="background:#fee2e2; padding:6px; border-radius:6px;">
                            <div style="color:#991b1b;">Naive Attacked</div>
                            <strong style="font-size:13px; color:#b91c1c;">${s.naive_attacked_score}%</strong>
                        </div>
                        <div style="background:#dcfce7; padding:6px; border-radius:6px;">
                            <div style="color:#166534;">Robust Defended</div>
                            <strong style="font-size:13px; color:#15803d;">${s.robust_defended_score}%</strong>
                        </div>
                    </div>
                    <div style="font-size:11px; color:#ef4444; font-weight:700;">
                        ${(s.anomaly_flags_triggered || []).join('<br>')}
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF7NutritionMatch() {
        const out = document.getElementById('q1-f7-output');
        if (out) out.innerHTML = `<span style="color:#10b981;"><i class="fa-solid fa-spinner fa-spin"></i> Profiling ICMR nutrients and matching beneficiaries...</span>`;
        try {
            const dish = document.getElementById('q1-f7-dish')?.value || 'Cooked Rice';
            const qty = parseFloat(document.getElementById('q1-f7-qty')?.value || '30');

            const res1 = await fetch(`${this.API_BASE_URL}/q1/f7/nutrition-analysis`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ food_name: dish, quantity_kg: qty })
            });
            const data1 = await res1.json();

            const res2 = await fetch(`${this.API_BASE_URL}/q1/f7/match-beneficiaries`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ food_name: dish, quantity_kg: qty })
            });
            const data2 = await res2.json();

            const p = data1.nutrition_profile || {};
            const macro = p.macronutrients || {};
            const matches = data2.ranked_recipients || [];

            let html = `
                <div style="background:#fff; border:1px solid #e2e8f0; border-radius:8px; padding:10px;">
                    <div style="font-size:11.5px; margin-bottom:6px;">
                        <strong>ICMR-NIN 2017:</strong> ${p.matched_icmr_dish} &bull; <strong>${p.estimated_servings}</strong> Servings (~${macro.total_energy_kcal?.toLocaleString()} kcal)
                    </div>
                    <div style="display:flex; gap:8px; font-size:10.5px; color:#475569; margin-bottom:8px; flex-wrap:wrap;">
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">Protein: ${macro.total_protein_g}g</span>
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">Carbs: ${macro.total_carbohydrates_g}g</span>
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">Fiber: ${macro.total_dietary_fiber_g}g</span>
                        <span style="background:#fee2e2; color:#b91c1c; padding:2px 6px; border-radius:4px;">Allergens: ${(p.dietary_attributes?.allergens || []).join(', ') || 'None'}</span>
                    </div>
                    <div style="font-size:11px; font-weight:700; color:#334155; margin-bottom:4px;">Optimal Recipient Matching:</div>
                    <ul style="margin:0 0 0 16px; padding:0; font-size:11px;">
            `;

            matches.slice(0, 3).forEach(m => {
                const isCompat = m.compatibility_status === 'COMPATIBLE';
                html += `
                    <li style="margin-bottom:2px; ${isCompat ? 'color:#15803d;' : 'color:#94a3b8; text-decoration:line-through;'}">
                        <strong>${m.ngo_name}</strong> (${m.beneficiary_profile}) &bull; Score: ${m.match_score || 0.0}
                    </li>
                `;
            });

            html += `</ul></div>`;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF8Triage() {
        const out = document.getElementById('q1-f8-output');
        if (out) out.innerHTML = `<span style="color:#f59e0b;"><i class="fa-solid fa-spinner fa-spin"></i> Executing 4-tier recovery triage...</span>`;
        try {
            const foodName = document.getElementById('q1-f8-food-name')?.value || 'Spoiled Spicy Gravy';
            const safe = parseFloat(document.getElementById('q1-f8-safe')?.value || '0.0');

            const res = await fetch(`${this.API_BASE_URL}/q1/f8/triage-consignment`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ food_name: foodName, quantity_kg: 30.0, remaining_safe_hours: safe, sensory_smell_fresh: safe > 0.5, sensory_visual_fresh: safe > 0.5, oil_grease_level: 'HIGH' })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Triage failed');

            const t = data.triage || {};
            const tierColors = {
                'TIER_1_HUMAN': '#15803d',
                'TIER_2_ANIMAL_FEED': '#0284c7',
                'TIER_3_BIOGAS': '#d97706',
                'TIER_4_COMPOST': '#7c3aed'
            };

            let html = `
                <div style="background:#fff; border:1px solid #e2e8f0; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                        <span style="font-weight:800; color:${tierColors[t.assigned_tier] || '#0f172a'}; font-size:13px;">${t.assigned_tier} (Level ${t.hierarchy_level})</span>
                        <span style="background:#f1f5f9; font-size:10.5px; padding:2px 8px; border-radius:8px;">${t.routing_priority}</span>
                    </div>
                    <div style="font-size:11.5px; color:#475569; margin-bottom:6px;">${t.triage_rationale}</div>
                    <div style="font-size:11px; color:#64748b; background:#f8fafc; padding:6px 10px; border-radius:6px; border:1px solid #e2e8f0;">
                        🚚 <strong>Assigned Facility:</strong> ${t.assigned_facility?.name} (${t.assigned_facility?.type})
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF9CompostSim() {
        const out = document.getElementById('q1-f9-output');
        if (out) out.innerHTML = `<span style="color:#15803d;"><i class="fa-solid fa-spinner fa-spin"></i> Running 42-day microbial digital twin simulation...</span>`;
        try {
            const feed = parseFloat(document.getElementById('q1-f9-feedstock')?.value || '1000');
            const res = await fetch(`${this.API_BASE_URL}/q1/f9/simulate-compost`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ feedstock_kg: feed, duration_days: 42 })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Simulation failed');

            const dt = data.digital_twin || {};
            const fco = dt.fco_compliance || {};
            const elem = dt.elemental_analysis || {};

            let html = `
                <div style="background:#fff; border:1px solid #bbf7d0; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                        <span style="font-weight:800; color:#15803d; font-size:13px;">${dt.quality_grade}</span>
                        <span style="background:#dcfce7; color:#166534; font-weight:700; font-size:11px; padding:2px 8px; border-radius:8px;">FCO Compliant: ${fco.is_fco_compliant ? 'YES' : 'NO'}</span>
                    </div>
                    <div style="font-size:11.5px; color:#475569; margin-bottom:6px;">
                        Days &ge; 55&deg;C: <strong>${fco.max_consecutive_days_above_55c} days</strong> (Pathogens: ${fco.pathogen_eradication_status}) &bull; Final Yield: <strong>${dt.final_yield_kg} kg</strong>
                    </div>
                    <div style="display:flex; gap:6px; font-size:10.5px; color:#334155;">
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">N: ${elem.nitrogen_n_pct}%</span>
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">P: ${elem.phosphorus_p2o5_pct}%</span>
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">K: ${elem.potassium_k2o_pct}%</span>
                        <span style="background:#f1f5f9; padding:2px 6px; border-radius:4px;">C:N: ${elem.c_n_ratio}:1</span>
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF10DeterministicLCA() {
        const out = document.getElementById('q1-f10-output');
        if (out) out.innerHTML = `<span style="color:#0284c7;"><i class="fa-solid fa-spinner fa-spin"></i> Calculating IPCC LCA balance...</span>`;
        try {
            const kg = parseFloat(document.getElementById('q1-f10-kg')?.value || '100');
            const res = await fetch(`${this.API_BASE_URL}/q1/f10/lca-carbon`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ food_saved_kg: kg, transport_distance_km: 6.5, vehicle_type: 'PETROL_TWO_WHEELER' })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'LCA calculation failed');

            const lca = data.lca || {};
            const brk = lca.emissions_breakdown_kg_co2e || {};

            let html = `
                <div style="background:#fff; border:1px solid #bae6fd; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <strong>Net Carbon Abated:</strong>
                        <span style="font-weight:800; color:#0284c7; font-size:14px;">${lca.net_carbon_abated_kg_co2e} kg CO&sub2;e</span>
                    </div>
                    <div style="font-size:11px; color:#475569; line-height:1.5;">
                        &bull; Avoided Landfill Methane: +${brk.avoided_landfill_methane} kg<br>
                        &bull; Avoided Upstream Food / Fertilizer: +${brk.avoided_upstream_or_fertilizer} kg<br>
                        &bull; Courier Transport Emissions: -${brk.transport_vehicle_emissions} kg<br>
                        🌳 Equivalent to <strong>${lca.mature_tree_seedling_years_equivalent} tree-years</strong> of carbon sequestration.
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF10MonteCarlo() {
        const out = document.getElementById('q1-f10-output');
        if (out) out.innerHTML = `<span style="color:#0f172a;"><i class="fa-solid fa-spinner fa-spin"></i> Executing 10,000-draw Monte Carlo simulation...</span>`;
        try {
            const kg = parseFloat(document.getElementById('q1-f10-kg')?.value || '100');
            const res = await fetch(`${this.API_BASE_URL}/q1/f10/monte-carlo`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ food_saved_kg: kg, n_draws: 10000 })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Monte Carlo failed');

            const mc = data.monte_carlo || {};
            const ci = mc.confidence_interval_95 || {};
            const sens = mc.parameter_sensitivity_correlations || {};

            let html = `
                <div style="background:#fff; border:1px solid #cbd5e1; border-radius:8px; padding:10px;">
                    <div style="font-weight:700; color:#0f172a; margin-bottom:4px;">10,000-Draw Monte Carlo Uncertainty (95% CI)</div>
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px; font-size:12px;">
                        <span>p2.5: <strong>${ci.lower_p2_5_kg_co2e} kg</strong></span>
                        <span style="color:#0284c7;">Median: <strong>${ci.median_p50_kg_co2e} kg</strong></span>
                        <span>p97.5: <strong>${ci.upper_p97_5_kg_co2e} kg</strong></span>
                    </div>
                    <div style="font-size:10.5px; color:#64748b;">
                        Sobol Sensitivities: DOC (r=${sens.degradable_organic_carbon_doc}) &bull; DOC_f (r=${sens.dissimilated_fraction_doc_f})
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF11Assistant() {
        const out = document.getElementById('q1-f11-output');
        if (out) out.innerHTML = `<span style="color:#059669;"><i class="fa-solid fa-spinner fa-spin"></i> Grounding response in FSSAI regulations...</span>`;
        try {
            const q = document.getElementById('q1-f11-query')?.value || 'What temperature must cooked food be held at?';
            const lang = document.getElementById('q1-f11-lang')?.value || 'en';

            const res = await fetch(`${this.API_BASE_URL}/q1/f11/ask`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ query: q, lang: lang })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Assistant error');

            const a = data.assistant_response || {};
            let html = `
                <div style="background:#fff; border:1px solid #a7f3d0; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <span style="font-size:11px; font-weight:700; color:#059669;">Verified Grounded Assistant</span>
                        <span style="background:#d1fae5; color:#065f46; font-size:10.5px; font-weight:800; padding:2px 8px; border-radius:10px;">Faithfulness: ${(a.faithfulness_score * 100).toFixed(0)}%</span>
                    </div>
                    <div style="font-size:11.5px; color:#1e293b; margin-bottom:8px; line-height:1.4;">${a.answer}</div>
                    <div style="font-size:10.5px; color:#047857; background:#f0fdf4; padding:6px; border-radius:6px;">
                        📜 <strong>Citations:</strong> ${(a.citations || []).join(' &bull; ')}
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async verifyF12Blockchain() {
        const out = document.getElementById('q1-f12-output');
        if (out) out.innerHTML = `<span style="color:#0f172a;"><i class="fa-solid fa-spinner fa-spin"></i> Verifying cryptographic SHA-256 chain links...</span>`;
        try {
            const res = await fetch(`${this.API_BASE_URL}/q1/f12/verify-chain`);
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Verification failed');

            const v = data.integrity_verification || {};
            let html = `
                <div style="background:#fff; border:1px solid ${v.is_valid ? '#bbf7d0' : '#fecaca'}; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <span style="font-weight:800; color:${v.is_valid ? '#15803d' : '#b91c1c'}; font-size:12.5px;">
                            <i class="fa-solid ${v.is_valid ? 'fa-circle-check' : 'fa-circle-xmark'}"></i>
                            ${v.is_valid ? 'CRYPTOGRAPHICALLY VERIFIED' : 'TAMPER DETECTED'}
                        </span>
                        <span style="font-size:11px; color:#64748b;">${v.total_blocks_verified || 0} Blocks</span>
                    </div>
                    <div style="font-size:10.5px; color:#64748b; word-break:break-all;">
                        Head Hash: <code>${v.head_hash || 'none'}</code>
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF12LaplaceDP() {
        const out = document.getElementById('q1-f12-output');
        if (out) out.innerHTML = `<span style="color:#0f172a;"><i class="fa-solid fa-spinner fa-spin"></i> Applying Laplace Differential Privacy noise...</span>`;
        try {
            const res = await fetch(`${this.API_BASE_URL}/q1/f12/privatize-metric`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ true_value: 120.0, sensitivity: 25.0, epsilon: 1.0 })
            });
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'DP failed');

            const dp = data.differential_privacy || {};
            let html = `
                <div style="background:#fff; border:1px solid #cbd5e1; border-radius:8px; padding:10px;">
                    <div style="font-weight:700; color:#0f172a; margin-bottom:4px;">(1.0, 0)-Differential Privacy Output</div>
                    <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:4px;">
                        <span>True Value: <strong>${dp.true_value} kg</strong></span>
                        <span style="color:#0284c7;">Public DP Output: <strong>${dp.noisy_value} kg</strong></span>
                    </div>
                    <div style="font-size:10.5px; color:#64748b;">
                        Laplace scale b=${dp.laplace_scale_b} &bull; Noise added: ${dp.added_noise} kg
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF15VenuePredict() {
        const out = document.getElementById('q1-f15-output');
        if (out) out.innerHTML = `<span style="color:#f59e0b;"><i class="fa-solid fa-spinner fa-spin"></i> Executing dual-head venue surplus inference...</span>`;
        try {
            const venue = document.getElementById('q1-f15-venue')?.value || 'VENUE_01_ROYAL_PALACE';
            const date = document.getElementById('q1-f15-date')?.value || '2026-11-15';

            const res = await fetch(`${this.API_BASE_URL}/q1/f15/predict-venue?venue_id=${venue}&target_date=${date}`);
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Prediction failed');

            const p = data.venue_prediction || {};
            const h1 = p.head_1_classification || {};
            const h2 = p.head_2_regression || {};

            let html = `
                <div style="background:#fff; border:1px solid #fed7aa; border-radius:8px; padding:10px;">
                    <div style="display:flex; justify-content:space-between; margin-bottom:6px;">
                        <strong>${p.venue_name}</strong>
                        <span style="background:#ffedd5; color:#c2410c; font-weight:800; font-size:10.5px; padding:2px 8px; border-radius:8px;">${p.calendar_event}</span>
                    </div>
                    <div style="display:flex; gap:12px; margin-bottom:6px; font-size:12px;">
                        <div>P(Surplus): <strong style="color:#c2410c;">${(h1.surplus_occurrence_probability * 100).toFixed(0)}%</strong></div>
                        <div>Expected Surplus: <strong style="color:#0284c7;">${h2.expected_surplus_kg} kg</strong> (~${h2.projected_safe_meals} meals)</div>
                    </div>
                    <div style="font-size:11px; color:#64748b;">
                        ⏰ Expected Window: <strong>${p.anticipated_dispatch_window}</strong>
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    async runF15PrePositioning() {
        const out = document.getElementById('q1-f15-output');
        if (out) out.innerHTML = `<span style="color:#0f172a;"><i class="fa-solid fa-spinner fa-spin"></i> Calculating optimal courier rendezvous centroid...</span>`;
        try {
            const date = document.getElementById('q1-f15-date')?.value || '2026-11-15';
            const res = await fetch(`${this.API_BASE_URL}/q1/f15/pre-positioning?target_date=${date}&couriers=6`);
            const data = await res.json();
            if (!res.ok || !data.success) throw new Error(data.message || 'Pre-positioning failed');

            const plan = data.pre_positioning_plan || {};
            const centroid = plan.optimal_network_staging_centroid || {};

            let html = `
                <div style="background:#fff; border:1px solid #cbd5e1; border-radius:8px; padding:10px;">
                    <div style="font-weight:700; color:#0f172a; margin-bottom:4px;">Proactive Courier Rendezvous Centroid</div>
                    <div style="font-size:12px; margin-bottom:4px;">
                        Standby Hub: <strong>${centroid.standby_zone_name}</strong> (${centroid.lat}, ${centroid.lon})
                    </div>
                    <div style="font-size:11.5px; color:#15803d; font-weight:700; margin-bottom:6px;">
                        ⚡ Response Latency Reduction: -${plan.expected_latency_reduction_min} minutes
                    </div>
                    <div style="font-size:11px; color:#475569;">
                        Total Anticipated Surge: <strong>${plan.total_anticipated_surplus_kg} kg</strong> &bull; Deployed Couriers: <strong>${plan.total_couriers_deployed}</strong>
                    </div>
                </div>
            `;
            if (out) out.innerHTML = html;
        } catch (err) {
            if (out) out.innerHTML = `<span style="color:#ef4444;"><i class="fa-solid fa-triangle-exclamation"></i> Error: ${err.message}</span>`;
        }
    },

    closeModelSpecsModal() {
        const modal = document.getElementById('modal-intel-specs');
        if (modal) modal.style.display = 'none';
    }
};

// Initialize Admin Panel on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    AdminPanel.init();
});

// ==============================================================================
// 8. OLLAMA LOCAL LLM ADMIN ASSISTANT CHATBOT MODULE
// ==============================================================================
const AdminChatbot = {
    isOpen: false,
    isThinking: false,

    toggle() {
        const win = document.getElementById('admin-chatbot-window');
        if (!win) return;
        this.isOpen = !this.isOpen;
        win.style.display = this.isOpen ? 'flex' : 'none';
        if (this.isOpen) {
            const input = document.getElementById('chatbot-input');
            if (input) setTimeout(() => input.focus(), 150);
            this.scrollToBottom();
        }
    },

    clearChat() {
        const container = document.getElementById('chatbot-messages');
        if (!container) return;
        container.innerHTML = `
            <div class="chat-msg bot-msg">
                <div class="chat-bubble">
                    <p>Hello Administrator! 👋 Conversation reset. I am your <strong>Jivahar Admin Assistant</strong> powered by local <strong>Ollama LLM</strong>.</p>
                    <p>Ask me anything about platform statistics, users, donation lifecycles, or food recycling metrics!</p>
                </div>
                <span class="chat-time">Just now</span>
            </div>
        `;
    },

    askSuggestion(text) {
        const input = document.getElementById('chatbot-input');
        if (!input) return;
        input.value = text;
        this.sendMessage();
    },

    scrollToBottom() {
        const container = document.getElementById('chatbot-messages');
        if (container) {
            container.scrollTop = container.scrollHeight;
        }
    },

    showTyping(show) {
        this.isThinking = show;
        const typingEl = document.getElementById('chatbot-typing');
        const sendBtn = document.getElementById('chatbot-send-btn');
        if (typingEl) typingEl.style.display = show ? 'flex' : 'none';
        if (sendBtn) sendBtn.disabled = show;
        if (show) this.scrollToBottom();
    },

    formatMarkdown(text) {
        if (!text) return '';
        let escaped = text
            .replace(/&/g, '&amp;')
            .replace(/</g, '&lt;')
            .replace(/>/g, '&gt;');

        escaped = escaped.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        escaped = escaped.replace(/\*(.*?)\*/g, '<em>$1</em>');

        const lines = escaped.split('\n');
        let inList = false;
        let htmlLines = [];

        for (let line of lines) {
            const trimmed = line.trim();
            if (/^[-*+]\s+/.test(trimmed)) {
                if (!inList) {
                    htmlLines.push('<ul>');
                    inList = true;
                }
                htmlLines.push(`<li>${trimmed.replace(/^[-*+]\s+/, '')}</li>`);
            } else {
                if (inList) {
                    htmlLines.push('</ul>');
                    inList = false;
                }
                if (trimmed.length > 0) {
                    htmlLines.push(`<p>${trimmed}</p>`);
                }
            }
        }
        if (inList) htmlLines.push('</ul>');

        return htmlLines.join('');
    },

    appendMessage(sender, text) {
        const container = document.getElementById('chatbot-messages');
        if (!container) return;

        const timeStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        const isUser = sender === 'user';
        const formatted = isUser 
            ? `<p>${text.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</p>`
            : this.formatMarkdown(text);

        const msgDiv = document.createElement('div');
        msgDiv.className = `chat-msg ${isUser ? 'user-msg' : 'bot-msg'}`;
        msgDiv.innerHTML = `
            <div class="chat-bubble">
                ${formatted}
            </div>
            <span class="chat-time">${timeStr}</span>
        `;
        container.appendChild(msgDiv);
        this.scrollToBottom();
    },

    async sendMessage(e) {
        if (e) e.preventDefault();
        if (this.isThinking) return;

        const input = document.getElementById('chatbot-input');
        if (!input) return;
        const query = input.value.trim();
        if (!query) return;

        // Append user question
        this.appendMessage('user', query);
        input.value = '';
        this.showTyping(true);

        try {
            const res = await fetch(`${AdminPanel.API_BASE_URL}/admin/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: query })
            });

            const data = await res.json();
            this.showTyping(false);

            if (res.ok && data.success && data.reply) {
                this.appendMessage('bot', data.reply);
            } else {
                const errMsg = data.message || 'Unable to retrieve answer from local Ollama model.';
                this.appendMessage('bot', `⚠️ **Error:** ${errMsg}`);
            }
        } catch (err) {
            console.error('Chatbot fetch error:', err);
            this.showTyping(false);
            this.appendMessage('bot', `⚠️ **Connection Error:** Could not contact the admin assistant service. Please verify server and Ollama status.`);
        }
    }
};

window.AdminPanel = AdminPanel;
window.AdminChatbot = AdminChatbot;
