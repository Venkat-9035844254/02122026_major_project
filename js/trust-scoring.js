/**
 * Jivahar Multi-Role Feedback & Dynamic Bayesian Trust Scoring Client Engine
 * =========================================================================
 * Provides dynamic animated badges, SVG score gauge, peer review modals,
 * and reputation breakdown components.
 */

(function () {
    const API_BASE = (() => {
        if (typeof window !== 'undefined' && window.location) {
            const port = window.location.port;
            const hostname = window.location.hostname || '127.0.0.1';
            if (port === '5000') return `${window.location.origin}/api`;
            if (window.location.protocol === 'file:' || (port && port !== '5000')) {
                const apiHost = (hostname === 'localhost' || hostname === '127.0.0.1') ? '127.0.0.1' : hostname;
                return `http://${apiHost}:5000/api`;
            }
            if (window.location.origin && window.location.origin.startsWith('http')) {
                return `${window.location.origin}/api`;
            }
        }
        return 'http://127.0.0.1:5000/api';
    })();

    const TIER_META = {
        platinum: {
            label: "Platinum Verified Partner",
            badgeClass: "badge-platinum-glow",
            icon: "fa-solid fa-certificate",
            color: "#10b981",
            description: "Exceptional reliability, flawless completions, and stellar partner reviews."
        },
        trusted: {
            label: "Trusted Community Member",
            badgeClass: "badge-trusted-blue",
            icon: "fa-solid fa-shield-check",
            color: "#2563eb",
            description: "Consistently dependable community member with verified track record."
        },
        standard: {
            label: "Standard Member",
            badgeClass: "badge-standard-slate",
            icon: "fa-solid fa-user-check",
            color: "#64748b",
            description: "Active participant building baseline reliability."
        },
        high_risk: {
            label: "Under Review / High Risk",
            badgeClass: "badge-risk-warning",
            icon: "fa-solid fa-triangle-exclamation",
            color: "#ef4444",
            description: "Flagged for frequent cancellations, disputes, or substandard ratings."
        }
    };

    function resolveTierKey(score) {
        if (score >= 90) return 'platinum';
        if (score >= 75) return 'trusted';
        if (score >= 50) return 'standard';
        return 'high_risk';
    }

    const JivaharTrust = {
        API_BASE,

        getTierMeta(score) {
            const key = resolveTierKey(score);
            return { key, ...TIER_META[key] };
        },

        /**
         * Returns an animated dynamic Bayesian Trust Badge HTML
         */
        renderBadgeHtml(score, options = {}) {
            const numScore = parseFloat(score || 83.3).toFixed(1);
            const tier = this.getTierMeta(numScore);
            const showScore = options.showScore !== false;
            const size = options.size || 'md';

            return `
                <div class="bayesian-trust-badge ${tier.badgeClass}" title="Bayesian Credibility Score: ${numScore}/100. ${tier.description}">
                    <i class="${tier.icon}"></i>
                    <span>${tier.label}</span>
                    ${showScore ? `<span class="badge-score-pill">${numScore}</span>` : ''}
                </div>
            `;
        },

        renderStarString(rating, max = 5) {
            const r = Math.max(0, Math.min(max, parseFloat(rating || 0)));
            const fullStars = Math.floor(r);
            const hasHalf = (r - fullStars) >= 0.4 && (r - fullStars) <= 0.8;
            let html = '<span class="star-rating-display">';
            for (let i = 1; i <= max; i++) {
                if (i <= fullStars) {
                    html += '<i class="fa-solid fa-star"></i>';
                } else if (i === fullStars + 1 && hasHalf) {
                    html += '<i class="fa-solid fa-star-half-stroke"></i>';
                } else {
                    html += '<i class="fa-regular fa-star empty"></i>';
                }
            }
            html += ` <strong style="color:#0f172a; margin-left:4px; font-size:12px;">${r.toFixed(1)}</strong></span>`;
            return html;
        },

        /**
         * Renders the complete Trust & Reputation Dashboard card
         */
        renderTrustDashboardCard(trustData, aggregates, targetContainerId) {
            const container = document.getElementById(targetContainerId);
            if (!container) return;

            const score = parseFloat(trustData.score || trustData.trust_score || 83.3).toFixed(1);
            const metrics = trustData.metrics || {};
            const tier = this.getTierMeta(score);

            const avgRating = aggregates.average_rating ? aggregates.average_rating.toFixed(1) : '5.0';
            const totalFeedbacks = aggregates.total_feedbacks || 0;
            const qualityAvg = aggregates.quality_average ? aggregates.quality_average.toFixed(1) : '5.0';
            const packAvg = aggregates.packaging_average ? aggregates.packaging_average.toFixed(1) : '5.0';
            const punctAvg = aggregates.punctuality_average ? aggregates.punctuality_average.toFixed(1) : '5.0';

            const strokeDashoffset = Math.max(0, 314 - (314 * (score / 100)));

            container.innerHTML = `
                <div class="trust-summary-card">
                    <div class="trust-card-grid">
                        <!-- Left: Circular Gauge -->
                        <div class="trust-gauge-container">
                            <div class="trust-gauge-circle">
                                <svg width="130" height="130" viewBox="0 0 120 120">
                                    <circle class="gauge-bg" cx="60" cy="60" r="50"></circle>
                                    <circle class="gauge-fill" cx="60" cy="60" r="50"
                                        stroke="${tier.color}"
                                        stroke-dasharray="314"
                                        style="stroke-dashoffset: ${strokeDashoffset};"></circle>
                                </svg>
                                <div class="gauge-center-text">
                                    <span class="gauge-score-num">${score}</span>
                                    <span class="gauge-score-max">out of 100</span>
                                </div>
                            </div>
                            <div style="margin-top: 12px;">
                                ${this.renderBadgeHtml(score)}
                            </div>
                        </div>

                        <!-- Center: Multi-Criteria Breakdown -->
                        <div class="criteria-bars-container">
                            <div style="margin-bottom: 4px;">
                                <h4 style="margin: 0; font-size: 15px; font-weight: 800; color: #0f172a;">Community Peer Evaluation</h4>
                                <p style="margin: 2px 0 0 0; font-size: 12px; color: #64748b;">Multi-criteria ratings from verified Recipients & Couriers (${totalFeedbacks} reviews)</p>
                            </div>

                            <div class="criteria-bar-item">
                                <div class="criteria-bar-header">
                                    <span><i class="fa-solid fa-bowl-food" style="color:#10b981; margin-right:6px;"></i> Food & Item Quality</span>
                                    <span>${qualityAvg} / 5.0</span>
                                </div>
                                <div class="criteria-bar-track">
                                    <div class="criteria-bar-fill fill-emerald" style="width: ${(qualityAvg/5)*100}%;"></div>
                                </div>
                            </div>

                            <div class="criteria-bar-item">
                                <div class="criteria-bar-header">
                                    <span><i class="fa-solid fa-box-open" style="color:#3b82f6; margin-right:6px;"></i> Packaging & Hygiene</span>
                                    <span>${packAvg} / 5.0</span>
                                </div>
                                <div class="criteria-bar-track">
                                    <div class="criteria-bar-fill fill-blue" style="width: ${(packAvg/5)*100}%;"></div>
                                </div>
                            </div>

                            <div class="criteria-bar-item">
                                <div class="criteria-bar-header">
                                    <span><i class="fa-solid fa-clock-check" style="color:#8b5cf6; margin-right:6px;"></i> Punctuality & Handover</span>
                                    <span>${punctAvg} / 5.0</span>
                                </div>
                                <div class="criteria-bar-track">
                                    <div class="criteria-bar-fill fill-purple" style="width: ${(punctAvg/5)*100}%;"></div>
                                </div>
                            </div>
                        </div>

                        <!-- Right: Bayesian Formulation Evidence Card -->
                        <div class="evidence-chips-panel">
                            <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e2e8f0; padding-bottom:8px;">
                                <strong style="font-size:12px; color:#1e293b;"><i class="fa-solid fa-calculator" style="color:#2563eb; margin-right:4px;"></i> Bayesian Engine Factors</strong>
                                <span style="font-size:10.5px; background:#e0f2fe; color:#0369a1; padding:2px 6px; border-radius:6px; font-weight:700;">Beta(10, 12)</span>
                            </div>

                            <div class="evidence-chip-row">
                                <span class="evidence-chip-label"><i class="fa-solid fa-circle-check" style="color:#10b981;"></i> Completed Deliveries</span>
                                <span class="evidence-chip-val">${metrics.completed_count || 0} (+1.0 wt)</span>
                            </div>

                            <div class="evidence-chip-row">
                                <span class="evidence-chip-label"><i class="fa-solid fa-comments" style="color:#3b82f6;"></i> Peer Reviews</span>
                                <span class="evidence-chip-val">${metrics.reviews_count || totalFeedbacks} (+2.0 wt)</span>
                            </div>

                            <div class="evidence-chip-row">
                                <span class="evidence-chip-label"><i class="fa-solid fa-ban" style="color:#f59e0b;"></i> Cancellations</span>
                                <span class="evidence-chip-val">${metrics.cancelled_count || 0} (-1.0 wt)</span>
                            </div>

                            <div class="evidence-chip-row">
                                <span class="evidence-chip-label"><i class="fa-solid fa-shield-virus" style="color:#ef4444;"></i> Dispute Penalties</span>
                                <span class="evidence-chip-val">${metrics.penalties_count || 0} (-3.0 wt)</span>
                            </div>

                            <div class="evidence-chip-row">
                                <span class="evidence-chip-label"><i class="fa-solid fa-hourglass-end" style="color:#64748b;"></i> Maturity Factor</span>
                                <span class="evidence-chip-val">${((metrics.account_age_weight || 1.0) * 100).toFixed(0)}% (Age ${metrics.account_age_days || 30}d)</span>
                            </div>
                        </div>
                    </div>
                </div>
            `;
        },

        /**
         * Load and display user reputation and reviews list
         */
        async loadUserReputation(userId, containerId, reviewsListContainerId) {
            try {
                const res = await fetch(`${this.API_BASE}/users/${userId}/feedbacks?limit=25`);
                const data = await res.json();
                if (!data.success) {
                    console.error("Failed loading reputation:", data.message);
                    return;
                }

                if (containerId) {
                    this.renderTrustDashboardCard(data.trust, data.aggregates, containerId);
                }

                if (reviewsListContainerId) {
                    const listEl = document.getElementById(reviewsListContainerId);
                    if (listEl) {
                        if (!data.feedbacks || data.feedbacks.length === 0) {
                            listEl.innerHTML = `
                                <div style="text-align:center; padding:36px; background:#f8fafc; border-radius:12px; border:1px dashed #cbd5e1; color:#64748b;">
                                    <i class="fa-solid fa-award" style="font-size:32px; color:#94a3b8; margin-bottom:12px;"></i>
                                    <h4 style="margin:0 0 6px 0; font-size:15px; color:#1e293b;">No Peer Reviews Yet</h4>
                                    <p style="margin:0; font-size:12.5px;">Once recipients or volunteers complete deliveries, verified feedback will appear here.</p>
                                </div>
                            `;
                        } else {
                            listEl.innerHTML = data.feedbacks.map(f => {
                                const role = (f.author_role || 'recipient').toLowerCase();
                                const avatarClass = role === 'courier' || role === 'volunteer' ? 'avatar-courier' : 'avatar-recipient';
                                const rolePillClass = role === 'courier' || role === 'volunteer' ? 'role-courier' : 'role-recipient';
                                const roleLabel = role === 'courier' || role === 'volunteer' ? 'Courier / Volunteer' : 'Recipient / Shelter';
                                const initial = (f.author_name || 'V').charAt(0).toUpperCase();
                                const formattedDate = f.created_at ? new Date(f.created_at).toLocaleDateString(undefined, {
                                    year: 'numeric', month: 'short', day: 'numeric'
                                }) : 'Recently';

                                return `
                                    <div class="feedback-card-item">
                                        <div class="feedback-top-row">
                                            <div class="reviewer-meta-group">
                                                <div class="reviewer-avatar-circle ${avatarClass}">${initial}</div>
                                                <div>
                                                    <div style="font-weight:700; font-size:14px; color:#0f172a;">${f.author_name || 'Verified Reviewer'}</div>
                                                    <div style="font-size:11.5px; color:#64748b;">${formattedDate} &bull; Transaction #${(f.transaction_id || '').slice(-6).toUpperCase()}</div>
                                                </div>
                                            </div>
                                            <div style="display:flex; align-items:center; gap:8px;">
                                                <span class="role-pill ${rolePillClass}"><i class="fa-solid fa-user-tag"></i> ${roleLabel}</span>
                                                ${this.renderStarString(f.rating)}
                                            </div>
                                        </div>

                                        ${f.feedback_text ? `<p class="feedback-comment-text">"${f.feedback_text}"</p>` : ''}

                                        <div class="feedback-criteria-mini-tags">
                                            <span><strong>Quality:</strong> ${parseFloat(f.quality_rating || f.rating).toFixed(1)} ★</span>
                                            <span>&bull;</span>
                                            <span><strong>Packaging:</strong> ${parseFloat(f.packaging_rating || f.rating).toFixed(1)} ★</span>
                                            <span>&bull;</span>
                                            <span><strong>Punctuality:</strong> ${parseFloat(f.punctuality_rating || f.rating).toFixed(1)} ★</span>
                                        </div>
                                    </div>
                                `;
                            }).join('');
                        }
                    }
                }
            } catch (err) {
                console.error("Error in loadUserReputation:", err);
            }
        },

        /**
         * Dynamic Feedback Modal Builder & Controller
         */
        ensureModalHtml() {
            if (document.getElementById('jivaharFeedbackModalOverlay')) return;

            const modalHtml = `
                <div id="jivaharFeedbackModalOverlay" class="feedback-modal-overlay">
                    <div class="feedback-modal-card">
                        <div class="feedback-modal-header">
                            <div>
                                <h3><i class="fa-solid fa-award"></i> Rate & Review Partner</h3>
                                <p id="fbModalSubTitle">Submit multi-criteria peer evaluation for completed handover</p>
                            </div>
                            <button type="button" class="feedback-modal-close" onclick="window.JivaharTrust.closeFeedbackModal()">&times;</button>
                        </div>

                        <form id="jivaharFeedbackForm" onsubmit="window.JivaharTrust.handleModalSubmit(event)">
                            <input type="hidden" id="fbTransactionId" />
                            <input type="hidden" id="fbTargetUserId" />
                            <input type="hidden" id="fbAuthorRole" />
                            <input type="hidden" id="fbAuthorName" />
                            <input type="hidden" id="fbAuthorId" />

                            <div class="feedback-modal-body">
                                <!-- Target Partner Brief -->
                                <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:12px 16px; display:flex; align-items:center; justify-content:space-between;">
                                    <div>
                                        <div style="font-size:11px; text-transform:uppercase; font-weight:800; color:#166534; letter-spacing:0.5px;">Evaluating Provider</div>
                                        <div id="fbTargetPartnerName" style="font-size:15px; font-weight:800; color:#14532d;">-</div>
                                    </div>
                                    <div id="fbTransactionTag" style="font-size:12px; font-weight:700; color:#15803d; background:#ffffff; padding:4px 10px; border-radius:8px; border:1px solid #86efac;">
                                        Order #-
                                    </div>
                                </div>

                                <!-- 1. Overall Rating -->
                                <div class="criteria-input-group">
                                    <div class="criteria-input-label">
                                        <span>Overall Experience *</span>
                                        <span class="criteria-input-desc">General rating for this consignment</span>
                                    </div>
                                    <div id="starPickerOverall" class="star-picker-container" data-field="rating"></div>
                                </div>

                                <!-- 2. Quality Rating -->
                                <div class="criteria-input-group">
                                    <div class="criteria-input-label">
                                        <span>Item / Food Quality *</span>
                                        <span class="criteria-input-desc">Freshness, edibility, and preparation</span>
                                    </div>
                                    <div id="starPickerQuality" class="star-picker-container" data-field="quality_rating"></div>
                                </div>

                                <!-- 3. Packaging Rating -->
                                <div class="criteria-input-group">
                                    <div class="criteria-input-label">
                                        <span>Packaging & Hygiene *</span>
                                        <span class="criteria-input-desc">Cleanliness, spill-proof containers</span>
                                    </div>
                                    <div id="starPickerPackaging" class="star-picker-container" data-field="packaging_rating"></div>
                                </div>

                                <!-- 4. Punctuality Rating -->
                                <div class="criteria-input-group">
                                    <div class="criteria-input-label">
                                        <span>Punctuality & Readiness *</span>
                                        <span class="criteria-input-desc">Timeliness during pickup & handover</span>
                                    </div>
                                    <div id="starPickerPunctuality" class="star-picker-container" data-field="punctuality_rating"></div>
                                </div>

                                <!-- Qualitative Comment -->
                                <div>
                                    <label style="display:block; font-size:13px; font-weight:700; color:#1e293b; margin-bottom:6px;">
                                        Qualitative Review & Partner Feedback
                                    </label>
                                    <textarea id="fbFeedbackText" class="feedback-textarea" rows="3" placeholder="Share specific details on food condition, packaging, and handover communication to help build trusted peer reputation..."></textarea>
                                </div>
                            </div>

                            <div class="feedback-modal-footer">
                                <button type="button" class="btn" style="background:#f1f5f9; color:#475569; font-weight:600; padding:8px 16px; border-radius:8px; border:none; cursor:pointer;" onclick="window.JivaharTrust.closeFeedbackModal()">Cancel</button>
                                <button type="submit" id="btnSubmitFeedback" class="btn" style="background:#16a34a; color:#ffffff; font-weight:700; padding:8px 20px; border-radius:8px; border:none; cursor:pointer; display:flex; align-items:center; gap:6px;">
                                    <i class="fa-solid fa-paper-plane"></i> Submit Feedback
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            `;
            document.body.insertAdjacentHTML('beforeend', modalHtml);
        },

        initStarPickers() {
            const pickerConfigs = [
                { id: 'starPickerOverall', field: 'rating', val: 5 },
                { id: 'starPickerQuality', field: 'quality_rating', val: 5 },
                { id: 'starPickerPackaging', field: 'packaging_rating', val: 5 },
                { id: 'starPickerPunctuality', field: 'punctuality_rating', val: 5 }
            ];

            pickerConfigs.forEach(cfg => {
                const el = document.getElementById(cfg.id);
                if (!el) return;
                el.innerHTML = '';
                el.dataset.value = cfg.val;

                for (let i = 1; i <= 5; i++) {
                    const btn = document.createElement('button');
                    btn.type = 'button';
                    btn.className = `star-picker-btn ${i <= cfg.val ? 'active' : ''}`;
                    btn.innerHTML = '<i class="fa-solid fa-star"></i>';
                    btn.dataset.star = i;

                    btn.addEventListener('mouseover', () => {
                        Array.from(el.children).forEach((child, idx) => {
                            child.classList.toggle('active', idx < i);
                        });
                    });

                    btn.addEventListener('mouseout', () => {
                        const current = parseInt(el.dataset.value || 5);
                        Array.from(el.children).forEach((child, idx) => {
                            child.classList.toggle('active', idx < current);
                        });
                    });

                    btn.addEventListener('click', () => {
                        el.dataset.value = i;
                        Array.from(el.children).forEach((child, idx) => {
                            child.classList.toggle('active', idx < i);
                        });
                    });

                    el.appendChild(btn);
                }
            });
        },

        openFeedbackModal(transactionId, targetUserId, targetUserName, role, callback) {
            this.ensureModalHtml();
            this.initStarPickers();
            this._submitCallback = callback;

            document.getElementById('fbTransactionId').value = transactionId || '';
            document.getElementById('fbTargetUserId').value = targetUserId || '';
            document.getElementById('fbAuthorRole').value = role || 'recipient';

            const user = JSON.parse(localStorage.getItem('jivahar_user') || '{}');
            document.getElementById('fbAuthorName').value = user.name || (role === 'courier' ? 'Volunteer Courier' : 'Recipient NGO');
            document.getElementById('fbAuthorId').value = user._id || user.id || '';

            document.getElementById('fbTargetPartnerName').textContent = targetUserName || 'Verified Provider';
            document.getElementById('fbTransactionTag').textContent = `Transaction #${(transactionId || '').slice(-6).toUpperCase()}`;
            document.getElementById('fbFeedbackText').value = '';

            const overlay = document.getElementById('jivaharFeedbackModalOverlay');
            if (overlay) overlay.classList.add('active');
        },

        closeFeedbackModal() {
            const overlay = document.getElementById('jivaharFeedbackModalOverlay');
            if (overlay) overlay.classList.remove('active');
        },

        async handleModalSubmit(event) {
            event.preventDefault();
            const submitBtn = document.getElementById('btnSubmitFeedback');
            const originalText = submitBtn.innerHTML;

            const transactionId = document.getElementById('fbTransactionId').value;
            const targetUserId = document.getElementById('fbTargetUserId').value;
            const authorRole = document.getElementById('fbAuthorRole').value;
            const authorName = document.getElementById('fbAuthorName').value;
            const authorId = document.getElementById('fbAuthorId').value;
            const feedbackText = document.getElementById('fbFeedbackText').value;

            const rating = parseInt(document.getElementById('starPickerOverall').dataset.value || 5);
            const qualityRating = parseInt(document.getElementById('starPickerQuality').dataset.value || 5);
            const packagingRating = parseInt(document.getElementById('starPickerPackaging').dataset.value || 5);
            const punctualityRating = parseInt(document.getElementById('starPickerPunctuality').dataset.value || 5);

            const payload = {
                target_user_id: targetUserId,
                author_role: authorRole,
                author_name: authorName,
                author_id: authorId,
                rating: rating,
                quality_rating: qualityRating,
                packaging_rating: packagingRating,
                punctuality_rating: punctualityRating,
                feedback_text: feedbackText
            };

            try {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Submitting...';

                const res = await fetch(`${this.API_BASE}/transactions/${transactionId}/feedback`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(payload)
                });

                const data = await res.json();
                if (res.status === 201 && data.success) {
                    alert(`✅ Thank you! Feedback recorded.\n\nDonor Trust Score updated to: ${data.trust_score}/100 (${data.trust_tier}).`);
                    this.closeFeedbackModal();
                    if (typeof this._submitCallback === 'function') {
                        this._submitCallback(data);
                    }
                } else {
                    alert(`❌ Submission Error: ${data.message || 'Could not record feedback.'}`);
                }
            } catch (err) {
                alert(`❌ Network error while submitting feedback: ${err.message}`);
            } finally {
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalText;
            }
        }
    };

    window.JivaharTrust = JivaharTrust;
})();

