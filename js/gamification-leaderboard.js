/**
 * Jivahar Gamification, Donor Karma & Community Hero Leaderboard Component
 * 
 * Features:
 *  - 4-Tier Badges (Green Seedling, Community Protector, Eco Champion, Earth Legend)
 *  - Dynamic Karma Points ledger (Meals + Deliveries + NGO/Volunteer Feedback points)
 *  - Interactive 3-Podium Hero Showcase for Top 1, 2, 3 Donors
 *  - Public Leaderboard with Category Filters (Restaurants, Colleges, Individuals) & Monthly/All-time toggle
 *  - Donor Dashboard Gamification Widget with tier progress bar
 */

window.JivaharGamification = (function() {
    'use strict';

    let currentCategory = 'all';
    let currentTimeframe = 'all_time';

    function getTierBadgeClass(tierId) {
        switch(tierId) {
            case 'earth_legend': return 'tier-earth-legend';
            case 'eco_champion': return 'tier-eco-champion';
            case 'community_protector': return 'tier-community-protector';
            case 'green_seedling': return 'tier-green-seedling';
            default: return 'tier-green-seedling';
        }
    }

    return {
        /**
         * Renders Tier Badge HTML
         */
        renderTierBadgeHtml: function(tierBadge, options = {}) {
            if (!tierBadge) return '';
            const tierId = tierBadge.id || 'green_seedling';
            const badgeClass = getTierBadgeClass(tierId);
            const medal = tierBadge.medal || '🌱';
            const name = tierBadge.name || 'Hero';
            const desc = tierBadge.description || '';

            return `
                <span class="hero-tier-badge ${badgeClass}" title="${desc}">
                    <span>${medal}</span>
                    <span>${name}</span>
                </span>
            `;
        },

        /**
         * Renders Donor Dashboard Karma & Tier Progress Card
         */
        renderDonorKarmaCardHtml: function(gamification) {
            if (!gamification) return '';
            const totalKarma = gamification.total_karma || 0;
            const meals = gamification.meals_donated || 0;
            const deliveries = gamification.completed_deliveries || 0;
            const fbKarma = gamification.feedback_karma || 0;
            const ngoFbKarma = gamification.ngo_feedback_karma || 0;
            const courierFbKarma = gamification.courier_feedback_karma || 0;
            const tier = gamification.tier_badge || {};
            const nextProg = gamification.next_tier_progress || {};
            const rank = gamification.leaderboard_rank || '-';

            const tierBadgeHtml = this.renderTierBadgeHtml(tier);
            const progPercent = nextProg.progress_percent != null ? nextProg.progress_percent : 50;
            const neededMeals = nextProg.meals_needed != null ? nextProg.meals_needed : 0;
            const nextTierName = nextProg.next_tier || 'Next Tier';

            return `
                <div class="donor-karma-card">
                    <div class="donor-karma-header">
                        <div class="donor-karma-title-box">
                            <i class="fa-solid fa-trophy" style="color:#f59e0b;"></i>
                            <div>
                                <h3>Community Hero Status & Karma Ledger</h3>
                                <p>Earn Karma Points through nutritious meals and positive reviews from NGOs and Couriers!</p>
                            </div>
                        </div>
                        <div style="display:flex; align-items:center; gap:8px;">
                            ${tierBadgeHtml}
                            <span class="tag-pill" style="background:#fef3c7; color:#b45309; font-weight:800; padding:4px 10px; border-radius:20px; font-size:11.5px; border:1px solid #fde68a;">
                                🏆 Rank #${rank}
                            </span>
                        </div>
                    </div>

                    <div class="donor-karma-grid">
                        <div class="donor-karma-stat">
                            <div class="stat-num" style="color:#15803d;">${totalKarma.toLocaleString()}</div>
                            <div class="stat-label">Total Karma Points</div>
                        </div>
                        <div class="donor-karma-stat">
                            <div class="stat-num">${meals.toLocaleString()}</div>
                            <div class="stat-label">Meals Rescued</div>
                        </div>
                        <div class="donor-karma-stat" title="Points awarded directly by NGO and Courier reviews">
                            <div class="stat-num" style="color:#0284c7;">+${fbKarma.toLocaleString()}</div>
                            <div class="stat-label">Feedback Karma</div>
                        </div>
                        <div class="donor-karma-stat">
                            <div class="stat-num">${deliveries}</div>
                            <div class="stat-label">Delivered Runs</div>
                        </div>
                    </div>

                    <!-- Peer Review Feedback Points Breakdown -->
                    <div style="background:#f8fafc; border:1px solid #e2e8f0; border-radius:10px; padding:10px 14px; margin-bottom:16px; font-size:12px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:8px;">
                        <div style="display:flex; align-items:center; gap:6px; color:#475569;">
                            <i class="fa-solid fa-star" style="color:#f59e0b;"></i>
                            <strong>Feedback Reputation Breakdown:</strong>
                        </div>
                        <div style="display:flex; gap:12px; font-weight:700;">
                            <span style="color:#047857;"><i class="fa-solid fa-building-ngo"></i> NGO Reviews: +${ngoFbKarma} pts</span>
                            <span style="color:#1d4ed8;"><i class="fa-solid fa-person-biking"></i> Courier Reviews: +${courierFbKarma} pts</span>
                        </div>
                    </div>

                    <!-- Next Tier Progress Bar -->
                    <div class="tier-progress-box">
                        <div class="tier-progress-header">
                            <span>Progress to <strong>${nextTierName}</strong></span>
                            <span>${nextProg.is_max_tier ? 'Pinnacle Reached 💎' : `${progPercent}% (${neededMeals} meals remaining)`}</span>
                        </div>
                        <div class="tier-progress-bar-bg">
                            <div class="tier-progress-bar-fill" style="width: ${progPercent}%;"></div>
                        </div>
                    </div>
                </div>
            `;
        },

        /**
         * Renders Top 3 Podium Showcase HTML
         */
        renderPodiumHtml: function(top3) {
            if (!top3 || top3.length === 0) return '';

            // Order for podium display: Rank 2 on left, Rank 1 in center, Rank 3 on right
            const rank1 = top3[0] || null;
            const rank2 = top3[1] || null;
            const rank3 = top3[2] || null;

            const renderCard = (entry, rankClass, posLabel, crownEmoji) => {
                if (!entry) return `<div class="podium-card ${rankClass}" style="opacity:0.3;"></div>`;
                const tierHtml = this.renderTierBadgeHtml(entry.tier_badge);
                const avgStars = entry.feedback_average_rating ? `${entry.feedback_average_rating} ★` : '5.0 ★';

                return `
                    <div class="podium-card ${rankClass}">
                        <div class="podium-crown">${crownEmoji}</div>
                        <div class="podium-avatar">${entry.avatar_initials || 'CH'}</div>
                        <span class="podium-rank-badge">${posLabel} Place</span>
                        <h4 class="podium-name" title="${entry.name}">${entry.name}</h4>
                        <div class="podium-category-pill">${entry.category_label || 'Community Hero'} • 📍 ${entry.city || 'Ballari'}</div>
                        <div style="margin-bottom:10px;">${tierHtml}</div>
                        <div class="podium-karma-box">
                            <div class="podium-karma-points">${(entry.total_karma || 0).toLocaleString()}</div>
                            <div class="podium-karma-label">Karma Points</div>
                            <div style="font-size:11px; color:#475569; margin-top:4px;">
                                🍲 ${entry.meals_donated || 0} meals • ⭐ ${avgStars} (${entry.feedback_count || 0} reviews)
                            </div>
                        </div>
                    </div>
                `;
            };

            return `
                <div class="podium-showcase">
                    ${renderCard(rank2, 'rank-2', '2nd', '🥈')}
                    ${renderCard(rank1, 'rank-1', '1st', '👑')}
                    ${renderCard(rank3, 'rank-3', '3rd', '🥉')}
                </div>
            `;
        },

        /**
         * Renders Leaderboard Table HTML
         */
        renderLeaderboardTableHtml: function(entries) {
            if (!entries || entries.length === 0) {
                return `<div style="text-align:center; padding:36px; color:#94a3b8;">No champions recorded in this category yet. Be the first to donate!</div>`;
            }

            const rows = entries.map((e) => {
                const rankNum = e.rank;
                let rankClass = '';
                if (rankNum === 1) rankClass = 'rank-top-1';
                else if (rankNum === 2) rankClass = 'rank-top-2';
                else if (rankNum === 3) rankClass = 'rank-top-3';

                const tierHtml = this.renderTierBadgeHtml(e.tier_badge);
                const avgStars = e.feedback_average_rating ? `${e.feedback_average_rating} ★` : '5.0 ★';
                const trustBadge = e.trust_badge ? `<span style="font-size:10px; font-weight:700; color:#0369a1; background:#e0f2fe; padding:2px 6px; border-radius:4px;">✓ ${e.trust_badge.tier_name || 'Verified'}</span>` : '';

                return `
                    <tr>
                        <td>
                            <div class="rank-number ${rankClass}">#${rankNum}</div>
                        </td>
                        <td>
                            <div class="donor-meta-cell">
                                <div class="donor-cell-avatar">${e.avatar_initials || 'CH'}</div>
                                <div>
                                    <div class="donor-name-text">${e.name} ${trustBadge}</div>
                                    <div class="donor-cat-text">${e.category_label || 'Community Donor'} • 📍 ${e.city || 'Ballari'}</div>
                                </div>
                            </div>
                        </td>
                        <td>
                            ${tierHtml}
                        </td>
                        <td>
                            <strong style="color:#0f172a;">${(e.meals_donated || 0).toLocaleString()}</strong>
                            <div style="font-size:11px; color:#64748b;">${e.completed_deliveries || 0} consignments</div>
                        </td>
                        <td>
                            <div style="font-weight:700; color:#d97706; display:flex; align-items:center; gap:4px;">
                                <i class="fa-solid fa-star"></i> ${avgStars}
                            </div>
                            <div style="font-size:11px; color:#64748b;">
                                +${(e.feedback_karma || 0).toLocaleString()} karma (${e.feedback_count || 0} reviews)
                            </div>
                        </td>
                        <td>
                            <div class="karma-points-cell">
                                ${(e.total_karma || 0).toLocaleString()} <small>pts</small>
                            </div>
                        </td>
                    </tr>
                `;
            }).join('');

            return `
                <div class="leaderboard-table-card">
                    <table class="leaderboard-table">
                        <thead>
                            <tr>
                                <th style="width: 60px;">Rank</th>
                                <th>Donor & Organization</th>
                                <th>Tier Badge</th>
                                <th>Meals Fed</th>
                                <th>Peer Reviews & Karma</th>
                                <th>Total Karma</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${rows}
                        </tbody>
                    </table>
                </div>
            `;
        },

        /**
         * Initializes Public Leaderboard Component inside target container
         */
        initPublicLeaderboard: function(containerId) {
            const container = document.getElementById(containerId);
            if (!container) return;

            const renderControls = () => {
                return `
                    <div class="leaderboard-controls-bar">
                        <div class="leaderboard-category-tabs" id="lb-cat-tabs">
                            <button class="leaderboard-tab-btn ${currentCategory === 'all' ? 'active' : ''}" data-cat="all">
                                🌟 All Heroes
                            </button>
                            <button class="leaderboard-tab-btn ${currentCategory === 'restaurant' ? 'active' : ''}" data-cat="restaurant">
                                🍽️ Restaurants & Caterers
                            </button>
                            <button class="leaderboard-tab-btn ${currentCategory === 'college' ? 'active' : ''}" data-cat="college">
                                🎓 Colleges & Hostels
                            </button>
                            <button class="leaderboard-tab-btn ${currentCategory === 'individual' ? 'active' : ''}" data-cat="individual">
                                👤 Individual Citizens
                            </button>
                        </div>

                        <div class="leaderboard-timeframe-toggle" id="lb-timeframe-toggle">
                            <button class="timeframe-btn ${currentTimeframe === 'all_time' ? 'active' : ''}" data-tf="all_time">
                                🏆 All-Time
                            </button>
                            <button class="timeframe-btn ${currentTimeframe === 'monthly' ? 'active' : ''}" data-tf="monthly">
                                📅 This Month
                            </button>
                        </div>
                    </div>
                    <div id="lb-podium-area"></div>
                    <div id="lb-table-area"></div>
                `;
            };

            container.innerHTML = renderControls();

            // Bind Event Listeners
            const catBtns = container.querySelectorAll('.leaderboard-tab-btn');
            catBtns.forEach(btn => {
                btn.addEventListener('click', (e) => {
                    catBtns.forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    currentCategory = btn.getAttribute('data-cat') || 'all';
                    this.fetchAndRender(containerId);
                });
            });

            const tfBtns = container.querySelectorAll('.timeframe-btn');
            tfBtns.forEach(btn => {
                btn.addEventListener('click', (e) => {
                    tfBtns.forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');
                    currentTimeframe = btn.getAttribute('data-tf') || 'all_time';
                    this.fetchAndRender(containerId);
                });
            });

            // Initial fetch
            this.fetchAndRender(containerId);
        },

        /**
         * Fetch leaderboard data and render podium & table
         */
        fetchAndRender: async function(containerId) {
            const podiumArea = document.getElementById('lb-podium-area');
            const tableArea = document.getElementById('lb-table-area');

            if (tableArea) {
                tableArea.innerHTML = `<div style="text-align:center; padding:36px; color:#64748b;"><i class="fa-solid fa-spinner fa-spin" style="margin-right:8px;"></i> Loading Community Hero Leaderboard...</div>`;
            }

            try {
                const apiBase = (window.location && window.location.origin && window.location.origin.startsWith('http'))
                    ? window.location.origin
                    : 'http://127.0.0.1:5000';

                const url = `${apiBase}/api/leaderboard?category=${currentCategory}&timeframe=${currentTimeframe}&limit=25`;
                const res = await fetch(url);
                if (!res.ok) throw new Error(`HTTP ${res.status}`);
                const data = await res.json();

                if (data && data.success && data.leaderboard) {
                    const entries = data.leaderboard;
                    const top3 = entries.slice(0, 3);

                    if (podiumArea) {
                        podiumArea.innerHTML = this.renderPodiumHtml(top3);
                    }
                    if (tableArea) {
                        tableArea.innerHTML = this.renderLeaderboardTableHtml(entries);
                    }
                } else {
                    if (tableArea) tableArea.innerHTML = `<p style="text-align:center; padding:20px; color:#ef4444;">Unable to load leaderboard.</p>`;
                }
            } catch(e) {
                console.warn('[Leaderboard] Fetch error:', e);
                if (tableArea) {
                    tableArea.innerHTML = `<p style="text-align:center; padding:20px; color:#ef4444;">Could not connect to server. Retrying...</p>`;
                }
            }
        },

        /**
         * Loads Donor's personalized gamification widget on dashboard
         */
        loadDonorDashboardGamification: async function(donorId, containerId) {
            const container = document.getElementById(containerId);
            if (!container || !donorId) return;

            try {
                const apiBase = (window.location && window.location.origin && window.location.origin.startsWith('http'))
                    ? window.location.origin
                    : 'http://127.0.0.1:5000';

                const url = `${apiBase}/api/donors/${donorId}/gamification`;
                const res = await fetch(url);
                if (res.ok) {
                    const data = await res.json();
                    if (data && data.success && data.gamification) {
                        container.innerHTML = this.renderDonorKarmaCardHtml(data.gamification);
                    }
                }
            } catch(e) {
                console.warn('[Donor Gamification] Widget load error:', e);
            }
        }
    };
})();
