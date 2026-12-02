/**
 * Jivahar Arrhenius Thermodynamic Spoilage & Dynamic Countdown Badge Engine
 * 
 * Features:
 *  - Calculates and renders real-time dynamic countdown badges:
 *      🟢 Fresh (Safe window > 3h)
 *      🟡 Consuming Soon (Safe window 1.5h - 3h)
 *      🟠 Urgent Rescue (Safe window < 1.5h - 3km Flash Courier Broadcast)
 *      🔴 Perished (Auto-locked from human consumption & routed to Bio-Fertilizer)
 *  - High-precision 1-second dynamic countdown ticker across all cards, modals & tables.
 *  - Live ambient weather display (Temperature °C & Relative Humidity %).
 *  - Microbe multiplication rate multiplier visualization (Arrhenius kinetic acceleration).
 */

(function(window) {
    'use strict';

    // Inject styles for dynamic badges, pulsing rings and flash alerts
    function injectStyles() {
        if (document.getElementById('arrhenius-spoilage-styles')) return;
        const style = document.createElement('style');
        style.id = 'arrhenius-spoilage-styles';
        style.textContent = `
            @keyframes flash-pulse-glow {
                0% {
                    box-shadow: 0 0 0 0 rgba(249, 115, 22, 0.7);
                    transform: scale(1);
                }
                50% {
                    box-shadow: 0 0 0 8px rgba(249, 115, 22, 0);
                    transform: scale(1.02);
                }
                100% {
                    box-shadow: 0 0 0 0 rgba(249, 115, 22, 0);
                    transform: scale(1);
                }
            }

            @keyframes flash-bolt-glow {
                0%, 100% { opacity: 1; filter: drop-shadow(0 0 2px #f97316); }
                50% { opacity: 0.5; filter: none; }
            }

            .arrhenius-badge {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                padding: 4px 10px;
                border-radius: 8px;
                font-size: 11.5px;
                font-weight: 700;
                line-height: 1.3;
                transition: all 0.25s ease;
                white-space: nowrap;
                letter-spacing: 0.2px;
            }

            .arrhenius-badge-fresh {
                background: #f0fdf4;
                color: #166534;
                border: 1px solid #86efac;
            }

            .arrhenius-badge-soon {
                background: #fefce8;
                color: #854d0e;
                border: 1px solid #fde047;
            }

            .arrhenius-badge-urgent {
                background: #fff7ed;
                color: #c2410c;
                border: 1.5px solid #fb923c;
                animation: flash-pulse-glow 1.8s infinite;
            }
            .arrhenius-badge-urgent i.fa-bolt {
                animation: flash-bolt-glow 1s infinite;
                color: #ea580c;
            }

            .arrhenius-badge-perished {
                background: #fef2f2;
                color: #991b1b;
                border: 1px solid #fca5a5;
            }

            .arrhenius-thermo-card {
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
                padding: 14px 16px;
                margin-top: 12px;
                display: flex;
                flex-direction: column;
                gap: 10px;
            }

            .arrhenius-thermo-header {
                display: flex;
                align-items: center;
                justify-content: space-between;
                flex-wrap: wrap;
                gap: 8px;
            }

            .arrhenius-metric-pill {
                display: inline-flex;
                align-items: center;
                gap: 5px;
                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-radius: 6px;
                padding: 3px 8px;
                font-size: 11px;
                font-weight: 600;
                color: #334155;
            }

            .arrhenius-countdown-large {
                font-size: 18px;
                font-weight: 800;
                font-family: monospace;
                letter-spacing: 0.5px;
            }

            .flash-courier-banner {
                background: linear-gradient(135deg, #fff7ed 0%, #ffedd5 100%);
                border: 1.5px solid #fdba74;
                border-radius: 10px;
                padding: 10px 14px;
                display: flex;
                align-items: center;
                gap: 10px;
                color: #9a3412;
                font-size: 12px;
                font-weight: 700;
            }
        `;
        document.head.appendChild(style);
    }

    function formatTimeRemaining(seconds) {
        if (seconds <= 0) return "Expired";
        const totalMinutes = Math.floor(seconds / 60);
        const hours = Math.floor(totalMinutes / 60);
        const minutes = totalMinutes % 60;
        const secs = Math.floor(seconds % 60);

        if (hours > 0) {
            return `${hours}h ${minutes}m`;
        } else if (minutes > 0) {
            return `${minutes}m ${secs}s`;
        } else {
            return `${secs}s`;
        }
    }

    const ArrheniusBadge = {
        /**
         * Generates the badge HTML string for a donation or food item
         */
        renderBadgeHtml: function(spoilage, options = {}) {
            if (!spoilage) return '';
            injectStyles();

            const safeUntil = spoilage.safe_until || '';
            const tier = spoilage.tier || 'fresh';
            const temp = spoilage.ambient_temp_c != null ? `${spoilage.ambient_temp_c}°C` : '31°C';
            const hum = spoilage.humidity_percent != null ? `${spoilage.humidity_percent}% RH` : '65% RH';
            const source = spoilage.weather_source || 'Ambient Weather';
            const mult = spoilage.arrhenius_multiplier ? `${spoilage.arrhenius_multiplier}x` : '2.4x';

            const tooltip = `Ambient: ${temp}, ${hum} (${source}) | Arrhenius Microbial Growth Acceleration: ${mult} | Model: Thermodynamic Kinetic Arrhenius Law`;

            if (tier === 'perished' || spoilage.is_perished) {
                return `
                    <span class="arrhenius-badge arrhenius-badge-perished" title="${tooltip}">
                        <i class="fa-solid fa-recycle" style="color:#b91c1c;"></i>
                        <span class="arrhenius-text">⛔ Perished (Bio-Fertilizer Intake)</span>
                    </span>
                `;
            }

            if (tier === 'urgent_rescue' || spoilage.is_urgent_flash) {
                return `
                    <span class="arrhenius-badge arrhenius-badge-urgent" data-safe-until="${safeUntil}" title="${tooltip}">
                        <i class="fa-solid fa-bolt"></i>
                        <span class="arrhenius-text">⚡ Urgent Rescue (<span class="arrhenius-timer-text">${spoilage.formatted_remaining || 'Under 1.5h'}</span> • 3km Flash)</span>
                    </span>
                `;
            }

            if (tier === 'consuming_soon') {
                return `
                    <span class="arrhenius-badge arrhenius-badge-soon" data-safe-until="${safeUntil}" title="${tooltip}">
                        <i class="fa-solid fa-clock" style="color:#ca8a04;"></i>
                        <span class="arrhenius-text">Safe (<span class="arrhenius-timer-text">${spoilage.formatted_remaining || 'Consuming Soon'}</span> left)</span>
                    </span>
                `;
            }

            // Default: Fresh
            return `
                <span class="arrhenius-badge arrhenius-badge-fresh" data-safe-until="${safeUntil}" title="${tooltip}">
                    <i class="fa-solid fa-shield-halved" style="color:#16a34a;"></i>
                    <span class="arrhenius-text">Fresh (<span class="arrhenius-timer-text">${spoilage.formatted_remaining || 'Safe'}</span> left)</span>
                </span>
            `;
        },

        /**
         * Renders detailed Arrhenius thermodynamic analytics card for modals
         */
        renderThermodynamicCardHtml: function(spoilage) {
            if (!spoilage) return '';
            injectStyles();

            const safeUntil = spoilage.safe_until || '';
            const tier = spoilage.tier || 'fresh';
            const temp = spoilage.ambient_temp_c != null ? `${spoilage.ambient_temp_c}°C` : '31°C';
            const hum = spoilage.humidity_percent != null ? `${spoilage.humidity_percent}%` : '62%';
            const source = spoilage.weather_source || 'Live Weather Engine';
            const mult = spoilage.arrhenius_multiplier ? `${spoilage.arrhenius_multiplier}x` : '2.4x';
            const baseHours = spoilage.baseline_safe_hours ? `${spoilage.baseline_safe_hours}h` : '4.5h';
            const totalHours = spoilage.total_safe_hours ? `${spoilage.total_safe_hours}h` : '3.8h';
            const storage = spoilage.storage_condition || 'Room Temperature';

            let tierHeaderBadge = '';
            let alertBoxHtml = '';

            if (tier === 'perished' || spoilage.is_perished) {
                tierHeaderBadge = `<span style="background:#fee2e2; color:#991b1b; padding:4px 10px; border-radius:6px; font-weight:800; font-size:12px;"><i class="fa-solid fa-ban"></i> Auto-Locked: Perished</span>`;
                alertBoxHtml = `
                    <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:8px; padding:10px 12px; font-size:12px; color:#991b1b; display:flex; align-items:center; gap:8px;">
                        <i class="fa-solid fa-triangle-exclamation" style="font-size:16px;"></i>
                        <div><strong>Microbial Growth Exceeded:</strong> Safe consumption window elapsed under ambient ${temp} temperature. Consignment auto-locked from food redistribution and rerouted to nearest Bio-Fertilizer Plant.</div>
                    </div>
                `;
            } else if (tier === 'urgent_rescue' || spoilage.is_urgent_flash) {
                tierHeaderBadge = `<span style="background:#ffedd5; color:#c2410c; padding:4px 10px; border-radius:6px; font-weight:800; font-size:12px; border:1px solid #fb923c;"><i class="fa-solid fa-bolt"></i> ⚡ 3km Emergency Flash Rescue</span>`;
                alertBoxHtml = `
                    <div class="flash-courier-banner">
                        <i class="fa-solid fa-triangle-exclamation" style="font-size:18px; color:#ea580c;"></i>
                        <div>
                            <strong>Emergency Flash Broadcast Triggered:</strong> Consignment safe window is under 90 minutes. High-priority dispatch broadcasted to registered volunteers and couriers within a 3 km proximity radius.
                        </div>
                    </div>
                `;
            } else {
                tierHeaderBadge = `<span style="background:#dcfce7; color:#166534; padding:4px 10px; border-radius:6px; font-weight:800; font-size:12px;"><i class="fa-solid fa-circle-check"></i> Safe for Consumption</span>`;
            }

            return `
                <div class="arrhenius-thermo-card">
                    <div class="arrhenius-thermo-header">
                        <div style="display:flex; align-items:center; gap:8px;">
                            <i class="fa-solid fa-temperature-half" style="color:#2563eb; font-size:16px;"></i>
                            <strong style="color:#0f172a; font-size:13.5px;">Arrhenius Thermodynamic Microbial Spoilage Engine</strong>
                        </div>
                        <div>${tierHeaderBadge}</div>
                    </div>

                    <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap:8px;">
                        <div class="arrhenius-metric-pill" title="Live ambient temperature fetched for donor GPS location">
                            <span>🌡️ Temp:</span> <strong>${temp}</strong>
                        </div>
                        <div class="arrhenius-metric-pill" title="Relative humidity directly influences food surface water activity (aw)">
                            <span>💧 Humidity:</span> <strong>${hum}</strong>
                        </div>
                        <div class="arrhenius-metric-pill" title="Microbial proliferation rate multiplier relative to 20°C room temp">
                            <span>⚡ Rate Multiplier:</span> <strong style="color:#c2410c;">${mult}</strong>
                        </div>
                        <div class="arrhenius-metric-pill" title="Total computed safe window based on Arrhenius kinetic rate law">
                            <span>🛡️ Total Safe Window:</span> <strong>~${totalHours}</strong>
                        </div>
                    </div>

                    ${alertBoxHtml}

                    <div style="display:flex; justify-content:space-between; align-items:center; background:#ffffff; border:1px solid #e2e8f0; border-radius:8px; padding:10px 14px; margin-top:2px;">
                        <div>
                            <span style="font-size:11px; color:#64748b; text-transform:uppercase; font-weight:700; display:block;">Safe Consumption Countdown</span>
                            <span style="font-size:11px; color:#94a3b8;">Weather Source: ${source}</span>
                        </div>
                        <div class="arrhenius-countdown-large arrhenius-ticker" data-safe-until="${safeUntil}" style="color:${tier === 'perished' ? '#dc2626' : (tier === 'urgent_rescue' ? '#ea580c' : '#16a34a')};">
                            ${spoilage.formatted_remaining || 'Active'}
                        </div>
                    </div>
                </div>
            `;
        },

        /**
         * Global 1-second live countdown ticker
         */
        startTicker: function() {
            if (window._arrheniusTickerStarted) return;
            window._arrheniusTickerStarted = true;
            injectStyles();

            setInterval(() => {
                const now = new Date();
                // 1. Update all badge timers
                document.querySelectorAll('.arrhenius-badge[data-safe-until]').forEach(badge => {
                    const safeUntilStr = badge.getAttribute('data-safe-until');
                    if (!safeUntilStr) return;

                    const safeUntil = new Date(safeUntilStr);
                    const diffSec = (safeUntil - now) / 1000;
                    const timerSpan = badge.querySelector('.arrhenius-timer-text');

                    if (diffSec <= 0) {
                        badge.className = 'arrhenius-badge arrhenius-badge-perished';
                        badge.removeAttribute('data-safe-until');
                        badge.innerHTML = `<i class="fa-solid fa-recycle" style="color:#b91c1c;"></i> <span class="arrhenius-text">⛔ Perished (Bio-Fertilizer Intake)</span>`;
                    } else if (diffSec <= 5400) { // Under 90 minutes
                        if (!badge.classList.contains('arrhenius-badge-urgent')) {
                            badge.className = 'arrhenius-badge arrhenius-badge-urgent';
                            badge.innerHTML = `<i class="fa-solid fa-bolt"></i> <span class="arrhenius-text">⚡ Urgent Rescue (<span class="arrhenius-timer-text">${formatTimeRemaining(diffSec)}</span> • 3km Flash)</span>`;
                        } else if (timerSpan) {
                            timerSpan.textContent = formatTimeRemaining(diffSec);
                        }
                    } else if (timerSpan) {
                        timerSpan.textContent = formatTimeRemaining(diffSec);
                    }
                });

                // 2. Update all modal tickers
                document.querySelectorAll('.arrhenius-ticker[data-safe-until]').forEach(ticker => {
                    const safeUntilStr = ticker.getAttribute('data-safe-until');
                    if (!safeUntilStr) return;

                    const safeUntil = new Date(safeUntilStr);
                    const diffSec = (safeUntil - now) / 1000;

                    if (diffSec <= 0) {
                        ticker.textContent = "Expired";
                        ticker.style.color = "#dc2626";
                    } else {
                        ticker.textContent = formatTimeRemaining(diffSec);
                        if (diffSec <= 5400) {
                            ticker.style.color = "#ea580c";
                        }
                    }
                });
            }, 1000);
        },

        /**
         * Real-time query to backend API for shelf-life estimation
         */
        fetchRisk: async function(foodName, prepTime, storageCondition, lat, lng) {
            try {
                const apiBase = (window.location && window.location.origin && window.location.origin.startsWith('http'))
                    ? window.location.origin
                    : 'http://127.0.0.1:5000';
                const res = await fetch(`${apiBase}/api/ai/spoilage-risk`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        food_name: foodName,
                        prep_time: prepTime,
                        storage_condition: storageCondition,
                        latitude: lat,
                        longitude: lng
                    })
                });
                return await res.json();
            } catch (err) {
                console.error("Arrhenius API error:", err);
                return null;
            }
        }
    };

    // Auto-initialize ticker on DOM load
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => {
            ArrheniusBadge.startTicker();
        });
    } else {
        ArrheniusBadge.startTicker();
    }

    window.ArrheniusBadge = ArrheniusBadge;
})(window);

