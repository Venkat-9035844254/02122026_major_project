// ==============================================================================
// JIVAHAR VOLUNTEER COURIER DISPATCH CONTROLLER (js/volunteer.js)
// Dynamic Missions, Dual GPS Route Navigator, Live Pool Claim & Courier AI
// ==============================================================================

const VolunteerHub = {
    // Universal API Base URL Resolution (detects Flask 5000, Live Server 5500/5501/5502+, file:, etc.)
    API_BASE: (() => {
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

    currentVolunteer: null,
    availabilityStatus: 'available', // available | busy | offline
    activeTab: 'active-missions',
    donationsCache: [],
    selectedRouteDonationId: null,
    pollTimer: null,
    lastPoolCount: null,

    // Map instances
    miniMapInstance: null,
    miniMapMarkers: [],
    miniMapPolyline: null,

    fullMapInstance: null,
    fullMapMarkers: [],
    fullMapPolyline: null,
    courierLiveMarker: null,

    init() {
        this.loadVolunteerProfile();
        this.initClock();
        this.loadVolunteerTasks();

        if (window.ArrheniusBadge && typeof window.ArrheniusBadge.startTicker === 'function') {
            window.ArrheniusBadge.startTicker();
        }

        // Real-time automatic polling every 10 seconds
        if (this.pollTimer) clearInterval(this.pollTimer);
        this.pollTimer = setInterval(() => {
            this.loadVolunteerTasks(true);
        }, 10000);
    },

    initClock() {
        const clockEl = document.getElementById('vol-live-clock');
        if (!clockEl) return;
        const update = () => {
            const now = new Date();
            const timeStr = now.toLocaleDateString('en-IN', {
                weekday: 'short', month: 'short', day: 'numeric',
                hour: '2-digit', minute: '2-digit', second: '2-digit',
                hour12: true
            });
            clockEl.textContent = `${timeStr} • Courier Dispatch Node (Port 5000)`;
        };
        update();
        setInterval(update, 1000);
    },

    loadVolunteerProfile() {
        let user = null;
        try {
            const userStr = localStorage.getItem('jivahar_user');
            if (userStr) {
                user = JSON.parse(userStr);
            }
        } catch(e) {}

        // Fallback default volunteer profile if testing directly
        if (!user || (user.role || '').toLowerCase() !== 'volunteer') {
            user = {
                name: 'Vaishnav',
                email: 'vaishnav@gmail.com',
                phone: '9449763351',
                role: 'volunteer'
            };
        }

        this.currentVolunteer = user;

        const nameEl = document.getElementById('vol-name');
        const emailEl = document.getElementById('vol-email');
        const avatarEl = document.getElementById('vol-avatar');
        const badgeEl = document.getElementById('vol-ngo-badge');

        if (nameEl) nameEl.textContent = user.name || 'Vaishnav';
        if (emailEl) emailEl.textContent = user.email || 'volunteer@jivahar.org';
        if (avatarEl && user.name) avatarEl.textContent = user.name.charAt(0).toUpperCase();
        if (badgeEl) {
            const ngoName = user.selected_ngo_name || 'Jivahar Partner NGO';
            badgeEl.innerHTML = `<i class="fa-solid fa-building-ngo"></i> Affiliated NGO: ${ngoName}`;
        }
    },

    toggleAvailability() {
        const pill = document.getElementById('vol-availability-toggle');
        const text = document.getElementById('vol-availability-text');
        if (!pill) return;

        if (this.availabilityStatus === 'available') {
            this.availabilityStatus = 'busy';
            pill.className = 'vol-availability-pill busy';
            if (text) text.textContent = 'On Active Run';
        } else if (this.availabilityStatus === 'busy') {
            this.availabilityStatus = 'offline';
            pill.className = 'vol-availability-pill offline';
            if (text) text.textContent = 'Off Duty';
        } else {
            this.availabilityStatus = 'available';
            pill.className = 'vol-availability-pill available';
            if (text) text.textContent = 'Available for Dispatch';
        }
    },

    switchTab(tabId, clickedEl) {
        this.activeTab = tabId;

        // Update active sidebar item
        document.querySelectorAll('.vol-sidebar-menu .vol-menu-item').forEach(el => el.classList.remove('active'));
        if (clickedEl) {
            clickedEl.classList.add('active');
        } else {
            const matchingLink = document.querySelector(`.vol-sidebar-menu .vol-menu-item[data-tab="${tabId}"]`);
            if (matchingLink) matchingLink.classList.add('active');
        }

        // Hide all view panels
        document.querySelectorAll('.vol-view-panel').forEach(panel => {
            panel.style.display = 'none';
        });

        // Show target view panel
        let targetPanelId = 'vol-active-missions-view';
        let pageTitle = 'Active Delivery Missions';

        if (tabId === 'active-missions') {
            targetPanelId = 'vol-active-missions-view';
            pageTitle = 'Active Delivery Missions';
        } else if (tabId === 'available-pool') {
            targetPanelId = 'vol-available-pool-view';
            pageTitle = 'Available Nearby Pickups Pool';
        } else if (tabId === 'completed-history') {
            targetPanelId = 'vol-completed-history-view';
            pageTitle = 'Completed Delivery History';
        } else if (tabId === 'route-map') {
            targetPanelId = 'vol-route-map-view';
            pageTitle = 'GPS Route Navigator & Turn-by-Turn Directions';
            setTimeout(() => this.initOrUpdateFullMap(), 150);
        }

        const targetPanel = document.getElementById(targetPanelId);
        if (targetPanel) {
            targetPanel.style.display = 'flex';
        }

        const titleEl = document.getElementById('topbar-page-title');
        if (titleEl) titleEl.textContent = pageTitle;

        this.renderCurrentView();
    },

    refreshAll() {
        this.loadVolunteerTasks();
    },

    async loadVolunteerTasks(isSilent = false) {
        const activeContainer = document.getElementById('active-tasks-container');
        if (!isSilent && activeContainer) {
            activeContainer.innerHTML = '<div style="text-align:center; padding:36px; color:var(--vol-text-muted);"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Syncing delivery missions...</div>';
        }

        try {
            // 1. Fetch live donations
            const res = await fetch(`${this.API_BASE}/donations/all`);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            const data = await res.json();

            if (data.success && Array.isArray(data.donations)) {
                this.donationsCache = data.donations;
                this.updateMetricsAndCounters(data.donations);
                this.renderCurrentView();

                // Auto initialize mini map on page load
                setTimeout(() => this.initOrUpdateMiniMap(), 200);
            }

            // 2. Fetch volunteer stats
            const volName = this.currentVolunteer ? this.currentVolunteer.name : '';
            const statsRes = await fetch(`${this.API_BASE}/volunteer/stats?volunteer_name=${encodeURIComponent(volName)}`);
            if (statsRes.ok) {
                const sData = await statsRes.json();
                if (sData.success && sData.stats) {
                    const st = sData.stats;
                    this.updateText('stat-kg-rescued', `${st.total_kg_rescued || 0} kg`);
                    this.updateText('stat-meals-saved', `${st.meals_saved || 0} meals delivered`);
                }
            }
        } catch (err) {
            if (!isSilent) {
                console.error('Error fetching volunteer tasks:', err);
                if (activeContainer) {
                    activeContainer.innerHTML = `<div style="text-align:center; padding:30px; color:#ef4444;">Failed to sync missions: ${err.message}</div>`;
                }
            }
        }
    },

    updateText(id, val) {
        const el = document.getElementById(id);
        if (el) el.textContent = val;
    },

    updateMetricsAndCounters(donations) {
        const myName = (this.currentVolunteer?.name || '').toLowerCase();
        const myPhone = this.currentVolunteer?.phone || '';
        const myId = String(this.currentVolunteer?._id || this.currentVolunteer?.id || '');
        const myNgoId = String(this.currentVolunteer?.selected_ngo_id || '');
        const myNgoName = String(this.currentVolunteer?.selected_ngo_name || '').toLowerCase().trim();

        // Active missions: Assigned to this volunteer or in transit
        const active = donations.filter(d => {
            const vol = (d.volunteer || '').toLowerCase();
            const phone = d.volunteer_phone || '';
            const vid = d.volunteer_id ? String(d.volunteer_id) : '';
            const isMine = (myId && vid === myId) || (myName && vol.includes(myName)) || (myPhone && phone.includes(myPhone));
            return (d.status === 'Picked Up' || d.status === 'In Transit' || (d.status === 'Accepted' && isMine));
        });

        // Available Pool: Accepted by volunteer's affiliated NGO, waiting for volunteer courier pickup
        const pool = donations.filter(d => {
            const isAccepted = (d.status === 'Accepted' && (!d.volunteer || d.volunteer === 'None')) || (d.status === 'Pending' && !myNgoId);
            if (!isAccepted) return false;

            const donNgoId = String(d.assigned_ngo?.id || d.assigned_ngo?._id || '');
            const donNgoName = String(d.assigned_ngo?.name || '').toLowerCase().trim();

            if (myNgoId && donNgoId) {
                return myNgoId === donNgoId;
            }
            if (myNgoName && donNgoName) {
                return myNgoName === donNgoName;
            }
            // Backward compatibility for volunteers with no selected NGO
            if (!myNgoId && !myNgoName) {
                return true;
            }
            return false;
        });

        // Completed: Delivered by this volunteer
        const completed = donations.filter(d => {
            const vol = (d.volunteer || '').toLowerCase();
            const vid = d.volunteer_id ? String(d.volunteer_id) : '';
            const isMine = (myId && vid === myId) || (myName && vol.includes(myName));
            return d.status === 'Delivered' && (isMine || !myName);
        });

        this.updateText('stat-active-pickups', active.length);
        this.updateText('stat-available-pool', pool.length);
        this.updateText('stat-completed-deliveries', completed.length);

        // Sidebar Badges
        const activeBadge = document.getElementById('sidebar-active-badge');
        if (activeBadge) {
            activeBadge.textContent = active.length;
            activeBadge.style.display = active.length > 0 ? 'inline-block' : 'none';
        }
        const poolBadge = document.getElementById('sidebar-pool-badge');
        if (poolBadge) {
            poolBadge.textContent = pool.length;
            poolBadge.style.display = pool.length > 0 ? 'inline-block' : 'none';
        }

        // Pill counts
        this.updateText('pill-count-active', active.length);
        this.updateText('pill-count-pool', pool.length);
        this.updateText('pill-count-completed', completed.length);

        // Notify volunteer if new mission arrived in the pool
        if (this.lastPoolCount !== null && pool.length > this.lastPoolCount) {
            const diff = pool.length - this.lastPoolCount;
            this.showNewMissionToast(diff);
        }
        this.lastPoolCount = pool.length;
    },

    showNewMissionToast(count) {
        let container = document.getElementById('vol-toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'vol-toast-container';
            container.style.cssText = 'position:fixed; top:20px; right:20px; z-index:9999; display:flex; flex-direction:column; gap:10px; pointer-events:none;';
            document.body.appendChild(container);
        }

        const toast = document.createElement('div');
        toast.style.cssText = 'pointer-events:auto; width:340px; background:#ffffff; border-radius:12px; border-left:5px solid #2563eb; box-shadow:0 12px 30px rgba(0,0,0,0.18); padding:14px 16px; display:flex; align-items:center; gap:12px; font-family:sans-serif;';
        toast.innerHTML = `
            <div style="width:36px; height:36px; border-radius:8px; background:#dbeafe; color:#1d4ed8; display:flex; align-items:center; justify-content:center; font-size:16px;">
                <i class="fa-solid fa-box-open"></i>
            </div>
            <div style="flex:1;">
                <strong style="font-size:13px; color:#0f172a; display:block;">New Food Rescue Mission!</strong>
                <p style="margin:2px 0 0; font-size:12px; color:#64748b;">${count} new pickup run(s) available in your pool.</p>
            </div>
            <button onclick="VolunteerHub.switchTab('available-pool'); this.parentElement.remove();" style="background:#2563eb; color:#fff; border:none; border-radius:6px; padding:4px 10px; font-size:11.5px; font-weight:700; cursor:pointer;">View Pool</button>
        `;
        container.appendChild(toast);
        setTimeout(() => { if (toast.parentElement) toast.remove(); }, 8000);
    },

    renderCurrentView() {
        if (this.activeTab === 'active-missions') {
            this.renderActiveMissions();
        } else if (this.activeTab === 'available-pool') {
            this.renderAvailablePool();
        } else if (this.activeTab === 'completed-history') {
            this.renderCompletedHistory();
        } else if (this.activeTab === 'route-map') {
            this.initOrUpdateFullMap();
        }
    },

    // =========================================================================
    // TAB 1: ACTIVE MISSIONS
    // =========================================================================
    renderActiveMissions() {
        const container = document.getElementById('active-tasks-container');
        if (!container) return;

        const myName = (this.currentVolunteer?.name || '').toLowerCase();
        const myPhone = this.currentVolunteer?.phone || '';

        const activeMissions = this.donationsCache.filter(d => {
            const vol = (d.volunteer || '').toLowerCase();
            const phone = d.volunteer_phone || '';
            const isMine = (myName && vol.includes(myName)) || (myPhone && phone.includes(myPhone));
            return (d.status === 'Picked Up' || d.status === 'In Transit' || (d.status === 'Accepted' && isMine));
        });

        if (activeMissions.length === 0) {
            container.innerHTML = `
                <div style="text-align:center; padding:48px 20px; background:#fff; border-radius:var(--vol-radius-lg); border:1px solid var(--vol-border);">
                    <i class="fa-solid fa-motorcycle" style="font-size:36px; color:#cbd5e1; margin-bottom:12px; display:block;"></i>
                    <h3 style="margin:0 0 4px 0; font-size:16px; font-weight:800; color:var(--vol-dark);">No Active Missions in Transit</h3>
                    <p style="margin:0 0 16px 0; font-size:13px; color:var(--vol-text-muted);">You have no pending pick-up tasks right now. Explore available consignments waiting in the pool!</p>
                    <button class="vol-btn-primary" onclick="VolunteerHub.switchTab('available-pool')">
                        <i class="fa-solid fa-box-open"></i> Browse Available Pickups
                    </button>
                </div>
            `;
            return;
        }

        container.innerHTML = activeMissions.map(m => this.createMissionCardHTML(m, 'active')).join('');
    },

    // =========================================================================
    // TAB 2: AVAILABLE PICKUP ASSIGNMENTS (POOL)
    // =========================================================================
    renderAvailablePool() {
        const container = document.getElementById('available-pool-container');
        if (!container) return;

        const myNgoId = String(this.currentVolunteer?.selected_ngo_id || '');
        const myNgoName = String(this.currentVolunteer?.selected_ngo_name || '').toLowerCase().trim();

        const pool = this.donationsCache.filter(d => {
            const isAccepted = (d.status === 'Accepted' && (!d.volunteer || d.volunteer === 'None')) || (d.status === 'Pending' && !myNgoId);
            if (!isAccepted) return false;

            const donNgoId = String(d.assigned_ngo?.id || d.assigned_ngo?._id || '');
            const donNgoName = String(d.assigned_ngo?.name || '').toLowerCase().trim();

            if (myNgoId && donNgoId) {
                return myNgoId === donNgoId;
            }
            if (myNgoName && donNgoName) {
                return myNgoName === donNgoName;
            }
            if (!myNgoId && !myNgoName) {
                return true;
            }
            return false;
        });

        if (pool.length === 0) {
            const ngoDisplay = this.currentVolunteer?.selected_ngo_name ? `for ${this.currentVolunteer.selected_ngo_name}` : 'in your pickup pool';
            container.innerHTML = `
                <div style="text-align:center; padding:48px 20px; background:#fff; border-radius:var(--vol-radius-lg); border:1px solid var(--vol-border);">
                    <i class="fa-solid fa-circle-check" style="font-size:36px; color:#10b981; margin-bottom:12px; display:block;"></i>
                    <h3 style="margin:0 0 4px 0; font-size:16px; font-weight:800; color:var(--vol-dark);">No Pending Pickup Assignments</h3>
                    <p style="margin:0; font-size:13px; color:var(--vol-text-muted);">All food donations ${ngoDisplay} are currently assigned or completed. New pickup assignments will appear here automatically when accepted.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = pool.map(m => this.createMissionCardHTML(m, 'pool')).join('');
    },

    // =========================================================================
    // TAB 3: COMPLETED DELIVERY HISTORY
    // =========================================================================
    renderCompletedHistory() {
        const container = document.getElementById('completed-history-container');
        if (!container) return;

        const myName = (this.currentVolunteer?.name || '').toLowerCase();
        const completed = this.donationsCache.filter(d => {
            const vol = (d.volunteer || '').toLowerCase();
            const isMine = myName && vol.includes(myName);
            return d.status === 'Delivered' && (isMine || !myName);
        });

        if (completed.length === 0) {
            container.innerHTML = `
                <div style="text-align:center; padding:48px 20px; background:#fff; border-radius:var(--vol-radius-lg); border:1px solid var(--vol-border);">
                    <i class="fa-solid fa-clock-rotate-left" style="font-size:36px; color:#cbd5e1; margin-bottom:12px; display:block;"></i>
                    <h3 style="margin:0 0 4px 0; font-size:16px; font-weight:800; color:var(--vol-dark);">No Completed Runs Yet</h3>
                    <p style="margin:0; font-size:13px; color:var(--vol-text-muted);">Deliveries you complete will be logged here with proof of delivery timestamps.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = completed.map(m => this.createMissionCardHTML(m, 'completed')).join('');
    },

    // =========================================================================
    // HELPER: CREATE MISSION CARD HTML
    // =========================================================================
    createMissionCardHTML(d, viewType) {
        const donId = (d._id || '').slice(-6).toUpperCase();
        const items = d.items || [];
        const itemsStr = items.map(it => `${it.name} (${it.quantity} ${it.unit || 'plates'})`).join(', ') || 'Food Consignment';
        const donorName = d.pickup_details?.contact_name || 'Donor';
        const donorPhone = d.pickup_details?.contact_phone || '';
        const donorAddr = d.pickup_details?.address || d.pickup_location?.address || 'Ballari Service Location';
        const pickupInstructions = d.pickup_instructions || d.pickup_details?.instructions || '';
        const ngoName = d.assigned_ngo?.name || 'Authorized Community Shelter';
        const ngoPhone = d.assigned_ngo?.phone || '';
        const ngoAcceptedAt = d.assigned_ngo?.accepted_at ? new Date(d.assigned_ngo.accepted_at).toLocaleTimeString([], { hour:'2-digit', minute:'2-digit' }) : '';
        const status = d.status || 'Pending';
        const assignStatus = d.assignment_status || (d.volunteer && d.volunteer !== 'None' ? 'Assigned to ' + d.volunteer : (status === 'Accepted' ? 'Waiting for Volunteer Pickup' : status));

        let badgeStyle = 'background:#eff6ff; color:#1d4ed8; border:1px solid #bfdbfe;';
        if (status === 'Delivered') badgeStyle = 'background:#ecfdf5; color:#059669; border:1px solid #a7f3d0;';
        else if (status === 'Picked Up' || status === 'In Transit') badgeStyle = 'background:#fef3c7; color:#b45309; border:1px solid #fde68a;';

        const isUrgentFlash = d.is_urgent_flash || (d.arrhenius_spoilage && d.arrhenius_spoilage.tier === 'urgent_rescue') || d.notification_cascade?.cascade_mode === 'broadcast_urgent';
        const isPerished = d.auto_locked_perished || (d.arrhenius_spoilage && d.arrhenius_spoilage.tier === 'perished') || (status && status.includes('Perished'));
        const arrheniusHtml = window.ArrheniusBadge ? window.ArrheniusBadge.renderBadgeHtml(d.arrhenius_spoilage) : '';

        const hasInedible = items.some(it => it.edibility && it.edibility.is_edible === false);
        const edibilityPill = hasInedible 
            ? `<span style="font-size:11px; color:#b91c1c; font-weight:700;"><i class="fa-solid fa-triangle-exclamation"></i> Inedible Scraps (Bio-Feedstock)</span>` 
            : `<span style="font-size:11px; color:#059669; font-weight:700;"><i class="fa-solid fa-circle-check"></i> Fresh Food (Safe Window ~2.5h)</span>`;

        let actionBtnHtml = '';
        if (isPerished && viewType !== 'completed') {
            actionBtnHtml = `
                <button class="vol-btn-outline" style="background:#fee2e2; color:#991b1b; border:1px solid #fca5a5; cursor:not-allowed;" disabled>
                    <i class="fa-solid fa-ban"></i> Auto-Locked: Perished
                </button>
            `;
        } else if (viewType === 'active') {
            if (status === 'Accepted') {
                actionBtnHtml = `
                    <button class="vol-btn-primary" onclick="VolunteerHub.startPickup('${d._id}')">
                        <i class="fa-solid fa-truck-fast"></i> Start Pickup & Transit
                    </button>
                `;
            } else {
                actionBtnHtml = `
                    <button class="vol-btn-success" onclick="VolunteerHub.completeDelivery('${d._id}')">
                        <i class="fa-solid fa-circle-check"></i> Complete & Delivered
                    </button>
                `;
            }
        } else if (viewType === 'pool') {
            actionBtnHtml = `
                <button class="vol-btn-primary" onclick="VolunteerHub.claimMission('${d._id}')">
                    <i class="fa-solid fa-hand-holding-heart"></i> Accept Pickup
                </button>
            `;
        } else if (viewType === 'completed') {
            const hasReviewed = Boolean(d.has_feedback_from_courier || d.has_feedback_from_volunteer);
            const reviewBtn = hasReviewed ? `
                <span class="badge-reviewed" style="margin-top:6px;">
                    <i class="fa-solid fa-circle-check"></i> Handover Reviewed
                </span>
            ` : `
                <button type="button" class="btn-rate-donor" style="margin-top:6px;" onclick="VolunteerHub.openDonorReviewModal('${d._id}', '${d.donor_id || ''}', '${escape(pLoc.contact_name || 'Donor Provider')}')">
                    <i class="fa-solid fa-star"></i> Rate Donor Handover
                </button>
            `;

            actionBtnHtml = `
                <div style="display:flex; flex-direction:column; align-items:flex-end; gap:4px;">
                    <span style="font-size:12px; color:#059669; font-weight:800;">
                        <i class="fa-solid fa-circle-check"></i> Successfully Handed Over
                    </span>
                    ${reviewBtn}
                </div>
            `;
        }

        let timeStr = 'Recent';
        if (d.created_at) {
            try {
                timeStr = new Date(d.created_at).toLocaleTimeString([], { hour:'2-digit', minute:'2-digit' }) + ', ' + new Date(d.created_at).toLocaleDateString([], { month:'short', day:'numeric' });
            } catch(e) {}
        }

        // Direct Google Maps Direction URL
        const pLoc = d.pickup_location || d.pickup_details || {};
        const donorLat = pLoc.latitude || pLoc.lat || 15.1684;
        const donorLng = pLoc.longitude || pLoc.lng || 76.8508;
        const googleMapsDirUrl = `https://www.google.com/maps/dir/?api=1&destination=${donorLat},${donorLng}&travelmode=two_wheeler`;

        const flashCourierBanner = isUrgentFlash ? `
            <div style="background:linear-gradient(90deg, #dc2626, #b91c1c); color:#ffffff; padding:10px 14px; border-radius:8px; font-weight:800; font-size:12px; display:flex; align-items:center; justify-content:space-between; margin-bottom:12px; box-shadow:0 2px 10px rgba(220,38,38,0.25);">
                <div style="display:flex; align-items:center; gap:8px;">
                    <i class="fa-solid fa-bolt-lightning" style="font-size:15px; color:#fef08a;"></i>
                    <span>3 KM EMERGENCY FLASH COURIER BROADCAST</span>
                </div>
                <span style="background:rgba(255,255,255,0.2); padding:2px 8px; border-radius:12px; font-size:11px;">Immediate Dispatch (&lt; 1.5h Safe Window)</span>
            </div>
        ` : '';

        return `
            <div class="vol-mission-card">
                ${flashCourierBanner}
                <div class="vol-mission-header">
                    <div class="vol-mission-title-box">
                        <span class="vol-mission-id">Mission #${donId} • ${timeStr}</span>
                        <h3>${itemsStr}</h3>
                        <div style="margin-top:4px; display:flex; align-items:center; gap:6px; flex-wrap:wrap;">
                            ${edibilityPill}
                            ${arrheniusHtml}
                        </div>
                    </div>
                    <div style="display:flex; flex-direction:column; align-items:flex-end; gap:4px;">
                        <span style="padding:4px 12px; border-radius:20px; font-size:11.5px; font-weight:800; ${badgeStyle}">
                            ${status}
                        </span>
                        <span style="font-size:11px; font-weight:700; color:#475569; background:#f1f5f9; padding:2px 8px; border-radius:6px; border:1px solid #cbd5e1;">
                            <i class="fa-solid fa-clipboard-check"></i> ${assignStatus}
                        </span>
                    </div>
                </div>

                <!-- 2-Step Route Grid -->
                <div class="vol-route-grid">
                    <div class="vol-route-step">
                        <span class="vol-route-step-label"><i class="fa-solid fa-arrow-up-from-bracket" style="color:#059669;"></i> Step 1: Donor Pickup Point</span>
                        <div class="vol-route-step-name">${donorName}</div>
                        <div class="vol-route-step-addr">${donorAddr}</div>
                        ${pickupInstructions ? `<div style="font-size:12px; color:#475569; margin-top:3px;"><i class="fa-solid fa-circle-info" style="color:#2563eb;"></i> <strong>Note:</strong> ${pickupInstructions}</div>` : ''}
                        <div style="display:flex; gap:10px; margin-top:4px;">
                            ${donorPhone ? `<a href="tel:${donorPhone}" class="vol-route-link"><i class="fa-solid fa-phone"></i> Call Donor (${donorPhone})</a>` : ''}
                            <a href="${googleMapsDirUrl}" target="_blank" class="vol-route-link" style="color:#2563eb;">
                                <i class="fa-solid fa-diamond-turn-right"></i> Navigate (Google Maps)
                            </a>
                        </div>
                    </div>

                    <div class="vol-route-step">
                        <span class="vol-route-step-label"><i class="fa-solid fa-location-dot" style="color:#2563eb;"></i> Step 2: Drop Destination</span>
                        <div class="vol-route-step-name">${ngoName}</div>
                        <div class="vol-route-step-addr">Authorized Community Shelter / Feeding Node</div>
                        ${ngoAcceptedAt ? `<div style="font-size:12px; color:#15803d; margin-top:3px;"><i class="fa-solid fa-clock"></i> NGO Accepted: ${ngoAcceptedAt}</div>` : ''}
                        <div style="display:flex; gap:10px; margin-top:4px;">
                            ${ngoPhone ? `<a href="tel:${ngoPhone}" class="vol-route-link"><i class="fa-solid fa-phone"></i> Call Shelter (${ngoPhone})</a>` : ''}
                        </div>
                    </div>
                </div>

                <!-- Mission Footer -->
                <div class="vol-mission-footer">
                    <button class="vol-btn-outline" onclick="VolunteerHub.navigateToMission('${d._id}')">
                        <i class="fa-solid fa-map-location-dot" style="color:#2563eb;"></i> Track Route on Live Map
                    </button>
                    <div>
                        ${actionBtnHtml}
                    </div>
                </div>
            </div>
        `;
    },

    // =========================================================================
    // TASK ACTIONS
    // =========================================================================
    async claimMission(donationId) {
        const volName = this.currentVolunteer?.name || 'Vaishnav';
        const volPhone = this.currentVolunteer?.phone || '9449763351';
        const volId = this.currentVolunteer?._id || this.currentVolunteer?.id || '';
        const vehicle = this.currentVolunteer?.vehicle || 'Two Wheeler';

        if (!confirm(`🚀 Ready to accept this pickup assignment?\n\nYou will be assigned as the courier for Donation #${donationId.slice(-6).toUpperCase()}.`)) {
            return;
        }

        try {
            const res = await fetch(`${this.API_BASE}/donations/update-status/${donationId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    status: 'In Transit',
                    volunteer_name: volName,
                    volunteer_phone: volPhone,
                    volunteer_id: volId,
                    vehicle: vehicle,
                    assignment_status: 'Assigned to Volunteer'
                })
            });

            const data = await res.json();
            if (res.status === 409 || data.status === 409) {
                alert(`⚠️ Assignment Unavailable: ${data.message || 'This pickup assignment has already been accepted by another volunteer.'}`);
                this.loadVolunteerTasks();
                return;
            }
            if (res.ok && data.success) {
                alert('🎉 Pickup Assignment Accepted! You are now assigned to collect this food donation.');
                this.loadVolunteerTasks();
                this.switchTab('active-missions');
            } else {
                alert(`❌ Error accepting pickup assignment: ${data.message || 'Unknown error'}`);
            }
        } catch (err) {
            console.error('Error accepting assignment:', err);
            alert(`❌ Network error accepting assignment.`);
        }
    },

    async startPickup(donationId) {
        const volName = this.currentVolunteer?.name || 'Vaishnav';
        const volPhone = this.currentVolunteer?.phone || '9449763351';

        try {
            const res = await fetch(`${this.API_BASE}/donations/update-status/${donationId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    status: 'Picked Up',
                    volunteer_name: volName,
                    volunteer_phone: volPhone
                })
            });

            const data = await res.json();
            if (res.ok && data.success) {
                alert('📦 Food Consignment picked up! Proceed safely to destination shelter.');
                this.loadVolunteerTasks();
            } else {
                alert(`❌ Error: ${data.message || 'Update failed'}`);
            }
        } catch (err) {
            console.error('Error starting pickup:', err);
            alert(`❌ Network error updating task status.`);
        }
    },

    async completeDelivery(donationId) {
        const volName = this.currentVolunteer?.name || 'Vaishnav';
        const volPhone = this.currentVolunteer?.phone || '9449763351';

        if (!confirm('✅ CONFIRM DELIVERY:\n\nHave you safely delivered and handed over this food consignment to the NGO shelter?')) {
            return;
        }

        try {
            const res = await fetch(`${this.API_BASE}/donations/update-status/${donationId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    status: 'Delivered',
                    volunteer_name: volName,
                    volunteer_phone: volPhone
                })
            });

            const data = await res.json();
            if (res.ok && data.success) {
                alert('🏆 Delivery Complete! Thank you for rescuing food and feeding those in need.');
                this.loadVolunteerTasks();
                this.switchTab('completed-history');

                const don = (this.donationsCache || []).find(d => String(d._id) === String(donationId));
                const dName = don?.pickup_location?.contact_name || don?.pickup_details?.contact_name || 'Donor Provider';
                const dId = don?.donor_id || '';
                setTimeout(() => {
                    if (confirm("Would you like to rate your pickup & handover experience with the donor?")) {
                        VolunteerHub.openDonorReviewModal(donationId, dId, dName);
                    }
                }, 500);
            } else {
                alert(`❌ Error: ${data.message || 'Update failed'}`);
            }
        } catch (err) {
            console.error('Error completing delivery:', err);
            alert(`❌ Network error completing delivery.`);
        }
    },

    openDonorReviewModal(donationId, donorId, donorName) {
        if (window.JivaharTrust) {
            window.JivaharTrust.openFeedbackModal(donationId, donorId, unescape(donorName), 'courier', () => {
                VolunteerHub.loadVolunteerTasks();
            });
        }
    },

    // =========================================================================
    // DUAL MAP ENGINE: MINI RADAR MAP & FULL ROUTE NAVIGATOR MAP
    // =========================================================================
    navigateToMission(donationId) {
        this.selectedRouteDonationId = donationId;
        this.switchTab('route-map');
    },

    initOrUpdateMiniMap() {
        const mapContainer = document.getElementById('vol-mini-map-container');
        if (!mapContainer || typeof L === 'undefined') return;

        let centerLat = 15.1684;
        let centerLng = 76.8508;

        if (!this.miniMapInstance) {
            this.miniMapInstance = L.map('vol-mini-map-container', {
                zoomControl: false,
                attributionControl: false
            }).setView([centerLat, centerLng], 13);

            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                maxZoom: 19
            }).addTo(this.miniMapInstance);
        } else {
            this.miniMapInstance.invalidateSize();
        }

        // Clear existing markers
        this.miniMapMarkers.forEach(m => this.miniMapInstance.removeLayer(m));
        this.miniMapMarkers = [];
        if (this.miniMapPolyline) {
            this.miniMapInstance.removeLayer(this.miniMapPolyline);
            this.miniMapPolyline = null;
        }

        // Find mission to plot
        const targetDonation = this.donationsCache.find(d => d._id === this.selectedRouteDonationId) ||
                               this.donationsCache.find(d => d.status === 'Picked Up' || d.status === 'In Transit' || d.status === 'Accepted') ||
                               this.donationsCache[0];

        let donorCoords = [15.168456, 76.850893]; // Pragathi Krishna Bank, Ballari Ring Road
        let dropCoords = [15.1450, 76.9200];    // Gandhi Nagar, Ballari

        if (targetDonation) {
            const pLoc = targetDonation.pickup_location || targetDonation.pickup_details || {};
            if (pLoc.latitude && pLoc.longitude) donorCoords = [Number(pLoc.latitude), Number(pLoc.longitude)];
            else if (pLoc.lat && pLoc.lng) donorCoords = [Number(pLoc.lat), Number(pLoc.lng)];
        }

        // Pickup Marker (Green)
        const pickupMarker = L.marker(donorCoords).addTo(this.miniMapInstance);
        pickupMarker.bindPopup('<b>🟢 Pickup: Donor Point</b>').openPopup();
        this.miniMapMarkers.push(pickupMarker);

        // Destination Marker (Blue)
        const dropMarker = L.marker(dropCoords).addTo(this.miniMapInstance);
        dropMarker.bindPopup('<b>🔵 Destination: Shelter</b>');
        this.miniMapMarkers.push(dropMarker);

        // Polyline Route
        this.miniMapPolyline = L.polyline([donorCoords, dropCoords], {
            color: '#2563eb',
            weight: 4,
            dashArray: '8, 8',
            opacity: 0.85
        }).addTo(this.miniMapInstance);

        this.miniMapInstance.fitBounds(this.miniMapPolyline.getBounds(), { padding: [40, 40] });
    },

    initOrUpdateFullMap() {
        const fullMapContainer = document.getElementById('vol-full-map-container');
        if (!fullMapContainer || typeof L === 'undefined') return;

        let centerLat = 15.1684;
        let centerLng = 76.8508;

        if (!this.fullMapInstance) {
            this.fullMapInstance = L.map('vol-full-map-container').setView([centerLat, centerLng], 13);

            L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
                attribution: '&copy; OpenStreetMap contributors',
                maxZoom: 19
            }).addTo(this.fullMapInstance);
        } else {
            this.fullMapInstance.invalidateSize();
        }

        // Clear existing markers
        this.fullMapMarkers.forEach(m => this.fullMapInstance.removeLayer(m));
        this.fullMapMarkers = [];
        if (this.fullMapPolyline) {
            this.fullMapInstance.removeLayer(this.fullMapPolyline);
            this.fullMapPolyline = null;
        }

        // Populate Route Selector Dropdown
        const selectEl = document.getElementById('vol-route-select-dropdown');
        if (selectEl && this.donationsCache.length > 0) {
            selectEl.innerHTML = this.donationsCache.map(d => {
                const donId = (d._id || '').slice(-6).toUpperCase();
                const item = d.items?.[0]?.name || 'Food Consignment';
                const status = d.status || 'Active';
                const isSelected = d._id === this.selectedRouteDonationId ? 'selected' : '';
                return `<option value="${d._id}" ${isSelected}>Mission #${donId}: ${item} (${status})</option>`;
            }).join('');
        }

        // Find active donation
        const targetDonation = this.donationsCache.find(d => d._id === this.selectedRouteDonationId) ||
                               this.donationsCache.find(d => d.status === 'Picked Up' || d.status === 'In Transit' || d.status === 'Accepted') ||
                               this.donationsCache[0];

        let donorCoords = [15.168456, 76.850893];
        let dropCoords = [15.1450, 76.9200];
        let donorName = 'Donor Point';
        let donorAddr = 'Ballari Ring Road, Karnataka';
        let ngoName = 'Authorized Partner Shelter';

        if (targetDonation) {
            const pLoc = targetDonation.pickup_location || targetDonation.pickup_details || {};
            if (pLoc.latitude && pLoc.longitude) donorCoords = [Number(pLoc.latitude), Number(pLoc.longitude)];
            else if (pLoc.lat && pLoc.lng) donorCoords = [Number(pLoc.lat), Number(pLoc.lng)];
            donorName = targetDonation.pickup_details?.contact_name || 'Donor Point';
            donorAddr = pLoc.address || 'Ballari Ring Road, Karnataka';
            ngoName = targetDonation.assigned_ngo?.name || 'Partner Community Shelter';
        }

        // 1. Pickup Marker (Green)
        const pickupMarker = L.marker(donorCoords).addTo(this.fullMapInstance);
        pickupMarker.bindPopup(`
            <div style="font-family:'Plus Jakarta Sans',sans-serif; padding:4px;">
                <strong style="color:#059669; font-size:13px; display:block;">🟢 Step 1: Donor Pickup</strong>
                <span style="font-size:12px; font-weight:700;">${donorName}</span><br>
                <span style="font-size:11px; color:#64748b;">${donorAddr}</span>
            </div>
        `).openPopup();
        this.fullMapMarkers.push(pickupMarker);

        // 2. Drop Destination Marker (Blue)
        const dropMarker = L.marker(dropCoords).addTo(this.fullMapInstance);
        dropMarker.bindPopup(`
            <div style="font-family:'Plus Jakarta Sans',sans-serif; padding:4px;">
                <strong style="color:#2563eb; font-size:13px; display:block;">🔵 Step 2: Shelter Handover</strong>
                <span style="font-size:12px; font-weight:700;">${ngoName}</span><br>
                <span style="font-size:11px; color:#64748b;">Authorized Community Shelter</span>
            </div>
        `);
        this.fullMapMarkers.push(dropMarker);

        // 3. Draw Route Polyline
        this.fullMapPolyline = L.polyline([donorCoords, dropCoords], {
            color: '#2563eb',
            weight: 5,
            opacity: 0.85,
            dashArray: '10, 10'
        }).addTo(this.fullMapInstance);

        this.fullMapInstance.fitBounds(this.fullMapPolyline.getBounds(), { padding: [60, 60] });

        // Update Distance & ETA Summary
        const distKm = (this.calcDistanceKm(donorCoords[0], donorCoords[1], dropCoords[0], dropCoords[1])).toFixed(1);
        const etaMins = Math.round(distKm * 3.5);
        this.updateText('route-summary-distance', `~${distKm} km`);
        this.updateText('route-summary-eta', `~${etaMins} mins by Bike/Scooter`);
        this.updateText('route-step1-name', donorName);
        this.updateText('route-step1-addr', donorAddr);
        this.updateText('route-step2-name', ngoName);

        // Setup Direct Google Maps GPS Navigation Link
        const gmapsBtn = document.getElementById('btn-launch-google-maps');
        if (gmapsBtn) {
            gmapsBtn.href = `https://www.google.com/maps/dir/?api=1&origin=${donorCoords[0]},${donorCoords[1]}&destination=${dropCoords[0]},${dropCoords[1]}&travelmode=two_wheeler`;
        }
    },

    onRouteSelectionChange(donationId) {
        this.selectedRouteDonationId = donationId;
        this.initOrUpdateFullMap();
    },

    locateCurrentPosition() {
        if (!navigator.geolocation) {
            alert('Geolocation is not supported by your browser.');
            return;
        }

        navigator.geolocation.getCurrentPosition(pos => {
            const userLat = pos.coords.latitude;
            const userLng = pos.coords.longitude;

            if (this.fullMapInstance) {
                if (this.courierLiveMarker) {
                    this.fullMapInstance.removeLayer(this.courierLiveMarker);
                }

                this.courierLiveMarker = L.marker([userLat, userLng]).addTo(this.fullMapInstance);
                this.courierLiveMarker.bindPopup('<b>🏍️ Your Live Courier Location</b>').openPopup();
                this.fullMapInstance.setView([userLat, userLng], 15);
            }
        }, err => {
            alert('Could not retrieve GPS coordinates. Defaulting to Ballari center.');
        }, { timeout: 6000 });
    },

    calcDistanceKm(lat1, lon1, lat2, lon2) {
        const R = 6371; // km
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
                  Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
                  Math.sin(dLon/2) * Math.sin(dLon/2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
        return R * c || 4.2;
    }
};

// Initialize Volunteer Dispatch on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    VolunteerHub.init();
});

// ==============================================================================
// VOLUNTEER COURIER NAVIGATION AI ASSISTANT CONTROLLER
// ==============================================================================
(function initVolAiChatController() {
    let chatOpen = false;

    window.toggleVolAiChat = function() {
        chatOpen = !chatOpen;
        const win = document.getElementById('vol-ai-window');
        const iconRobot = document.getElementById('vol-ai-icon-robot');
        const iconClose = document.getElementById('vol-ai-icon-close');
        
        if (!win) return;
        
        if (chatOpen) {
            win.style.display = 'flex';
            if (iconRobot) iconRobot.style.display = 'none';
            if (iconClose) iconClose.style.display = 'inline-block';
            const input = document.getElementById('vol-ai-input');
            if (input) setTimeout(() => input.focus(), 150);
        } else {
            win.style.display = 'none';
            if (iconRobot) iconRobot.style.display = 'inline-block';
            if (iconClose) iconClose.style.display = 'none';
        }
    };

    function appendMessage(sender, text, isMarkdown = false) {
        const container = document.getElementById('vol-ai-messages');
        if (!container) return;

        const row = document.createElement('div');
        row.style.display = 'flex';
        row.style.gap = '8px';
        row.style.alignItems = 'flex-start';

        if (sender === 'user') {
            row.style.justifyContent = 'flex-end';
            row.innerHTML = `
                <div style="background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%); color: #ffffff; padding: 10px 14px; border-radius: 14px; border-top-right-radius: 2px; font-size: 13px; line-height: 1.45; max-width: 85%; word-break: break-word;">
                    ${escapeHtml(text)}
                </div>
            `;
        } else {
            let formattedHtml = text;
            if (isMarkdown) {
                formattedHtml = text
                    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
                    .replace(/\n/g, '<br>')
                    .replace(/\*(.*?)\*/g, '<em>$1</em>')
                    .replace(/`(.*?)`/g, '<code style="background: rgba(0,0,0,0.06); padding: 2px 4px; border-radius: 4px; font-size: 11px;">$1</code>');
            }

            row.innerHTML = `
                <div style="width: 30px; height: 30px; border-radius: 50%; background: #dbeafe; color: #2563eb; display: flex; align-items: center; justify-content: center; font-size: 13px; flex-shrink: 0;">
                    <i class="fa-solid fa-person-biking"></i>
                </div>
                <div style="background: #ffffff; color: #0f172a; padding: 10px 14px; border-radius: 14px; border-top-left-radius: 2px; font-size: 13px; line-height: 1.45; max-width: 85%; word-break: break-word; border: 1px solid #e2e8f0; box-shadow: 0 1px 3px rgba(0,0,0,0.04);">
                    ${formattedHtml}
                </div>
            `;
        }

        container.appendChild(row);
        container.scrollTop = container.scrollHeight;
    }

    function showTypingIndicator() {
        const container = document.getElementById('vol-ai-messages');
        if (!container) return null;

        const row = document.createElement('div');
        row.id = 'vol-ai-typing';
        row.style.display = 'flex';
        row.style.gap = '8px';
        row.style.alignItems = 'flex-start';
        row.innerHTML = `
            <div style="width: 30px; height: 30px; border-radius: 50%; background: #dbeafe; color: #2563eb; display: flex; align-items: center; justify-content: center; font-size: 13px; flex-shrink: 0;">
                <i class="fa-solid fa-person-biking"></i>
            </div>
            <div style="background: #ffffff; color: #64748b; padding: 8px 14px; border-radius: 12px; border-top-left-radius: 2px; font-size: 12px; display: flex; align-items: center; gap: 6px; border: 1px solid #e2e8f0;">
                <i class="fa-solid fa-spinner fa-spin" style="color: #2563eb;"></i> Courier AI is checking route & tasks...
            </div>
        `;
        container.appendChild(row);
        container.scrollTop = container.scrollHeight;
        return row;
    }

    function removeTypingIndicator() {
        const el = document.getElementById('vol-ai-typing');
        if (el) el.remove();
    }

    function escapeHtml(str) {
        return (str || '').replace(/[&<>"']/g, function(m) {
            return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#039;' }[m];
        });
    }

    window.askVolAi = async function(customQuery = '') {
        const input = document.getElementById('vol-ai-input');
        const query = (customQuery || (input ? input.value : '')).trim();
        if (!query) return;

        if (input && !customQuery) input.value = '';

        if (!chatOpen) window.toggleVolAiChat();

        appendMessage('user', query);

        const volName = VolunteerHub.currentVolunteer?.name || 'Vaishnav';
        const volId = VolunteerHub.currentVolunteer?._id || '';

        showTypingIndicator();

        try {
            const res = await fetch(`${VolunteerHub.API_BASE}/volunteer/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    message: query,
                    vol_name: volName,
                    vol_id: volId
                })
            });

            removeTypingIndicator();

            if (res.ok) {
                const data = await res.json();
                if (data.success && data.reply) {
                    appendMessage('ai', data.reply, true);
                } else {
                    appendMessage('ai', data.message || "I could not retrieve your mission status right now. Please try again.");
                }
            } else {
                appendMessage('ai', "Unable to connect to the Courier dispatch server. Please check your connection.");
            }
        } catch (err) {
            removeTypingIndicator();
            console.error("Volunteer AI fetch error:", err);
            appendMessage('ai', "Network error connecting to Courier Navigation Assistant.");
        }
    };

    document.addEventListener('DOMContentLoaded', () => {
        const toggleBtn = document.getElementById('btn-toggle-vol-ai');
        const closeBtn = document.getElementById('btn-close-vol-ai');
        const sendBtn = document.getElementById('btn-send-vol-ai');
        const input = document.getElementById('vol-ai-input');

        if (toggleBtn) toggleBtn.addEventListener('click', window.toggleVolAiChat);
        if (closeBtn) closeBtn.addEventListener('click', window.toggleVolAiChat);
        if (sendBtn) sendBtn.addEventListener('click', () => window.askVolAi());
        if (input) {
            input.addEventListener('keydown', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    window.askVolAi();
                }
            });
        }
    });
})();

window.VolunteerHub = VolunteerHub;
