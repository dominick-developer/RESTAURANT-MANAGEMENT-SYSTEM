from pathlib import Path

Path("static/css/match_cards.css").write_text('''/* ═══════════════════════════════════════════════════════════════
   MATCH CARDS — Premium Design
   ═══════════════════════════════════════════════════════════════ */

/* Card base */
.match-card-pro {
    position: relative;
    background: white;
    border-radius: 24px;
    overflow: hidden;
    transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
    cursor: pointer;
    border: 1px solid rgba(0,0,0,0.06);
    box-shadow: 0 4px 12px rgba(0,0,0,0.04);
}

.dark .match-card-pro {
    background: #1f2937;
    border-color: rgba(255,255,255,0.08);
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
}

/* Hover effect — lift + glow */
.match-card-pro:hover {
    transform: translateY(-8px) scale(1.02);
    box-shadow: 0 24px 48px -12px rgba(14,165,233,0.3), 0 0 0 1px rgba(14,165,233,0.1);
}

.dark .match-card-pro:hover {
    box-shadow: 0 24px 48px -12px rgba(14,165,233,0.4), 0 0 0 1px rgba(14,165,233,0.2);
}

/* Live card */
.match-card-live {
    border: 2px solid #ef4444;
    animation: livePulse 2s ease-in-out infinite;
}

@keyframes livePulse {
    0%, 100% { box-shadow: 0 4px 12px rgba(239,68,68,0.2), 0 0 0 0 rgba(239,68,68,0.4); }
    50% { box-shadow: 0 4px 12px rgba(239,68,68,0.4), 0 0 0 8px rgba(239,68,68,0); }
}

/* Banner area */
.match-banner {
    height: 180px;
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
}

.match-banner::before {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(14,165,233,0.95) 0%, rgba(2,132,199,0.95) 100%);
    z-index: 1;
}

.dark .match-banner::before {
    background: linear-gradient(135deg, rgba(2,132,199,0.95) 0%, rgba(3,105,161,0.95) 100%);
}

/* Stadium pattern overlay */
.match-banner::after {
    content: '';
    position: absolute;
    inset: 0;
    background-image: 
        radial-gradient(circle at 20% 40%, rgba(255,255,255,0.15) 0%, transparent 50%),
        radial-gradient(circle at 80% 60%, rgba(255,255,255,0.1) 0%, transparent 50%),
        repeating-linear-gradient(45deg, transparent, transparent 10px, rgba(255,255,255,0.03) 10px, rgba(255,255,255,0.03) 20px);
    z-index: 2;
}

.match-banner-img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    z-index: 0;
}

/* Flags kwenye banner */
.match-banner-content {
    position: relative;
    z-index: 3;
    display: flex;
    align-items: center;
    gap: 24px;
}

.match-flag-large {
    width: 80px;
    height: 56px;
    object-fit: cover;
    border-radius: 8px;
    box-shadow: 0 8px 24px rgba(0,0,0,0.3), 0 0 0 3px rgba(255,255,255,0.3);
    transition: transform 0.3s ease;
}

.match-card-pro:hover .match-flag-large {
    transform: scale(1.1) rotate(-2deg);
}

.match-card-pro:hover .match-flag-large:last-child {
    transform: scale(1.1) rotate(2deg);
}

.match-vs-badge {
    font-size: 20px;
    font-weight: 900;
    color: white;
    text-shadow: 0 2px 8px rgba(0,0,0,0.5);
    letter-spacing: 2px;
    padding: 8px 16px;
    background: rgba(0,0,0,0.3);
    backdrop-filter: blur(8px);
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.2);
}

/* Top-right date badge */
.match-date-badge {
    position: absolute;
    top: 16px;
    right: 16px;
    z-index: 4;
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(12px);
    border-radius: 12px;
    padding: 8px 12px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.dark .match-date-badge {
    background: rgba(31,41,55,0.95);
}

.match-date-day {
    font-size: 20px;
    font-weight: 900;
    line-height: 1;
    color: #0ea5e9;
}

.match-date-month {
    font-size: 10px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #6b7280;
    margin-top: 2px;
}

/* Top-left league badge */
.match-league-badge {
    position: absolute;
    top: 16px;
    left: 16px;
    z-index: 4;
    background: rgba(0,0,0,0.5);
    backdrop-filter: blur(8px);
    color: white;
    font-size: 10px;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 1px;
    border: 1px solid rgba(255,255,255,0.2);
}

/* LIVE indicator */
.match-live-badge {
    position: absolute;
    top: 16px;
    left: 16px;
    z-index: 4;
    background: #ef4444;
    color: white;
    font-size: 10px;
    font-weight: 900;
    padding: 6px 12px;
    border-radius: 999px;
    text-transform: uppercase;
    letter-spacing: 1px;
    display: flex;
    align-items: center;
    gap: 6px;
    box-shadow: 0 4px 12px rgba(239,68,68,0.5);
}

.match-live-dot {
    width: 6px;
    height: 6px;
    background: white;
    border-radius: 50%;
    animation: liveDotPulse 1.5s ease-in-out infinite;
}

@keyframes liveDotPulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.5; transform: scale(1.3); }
}

/* Content area */
.match-content {
    padding: 20px;
}

.match-teams-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 16px;
}

.match-team {
    flex: 1;
    text-align: center;
    min-width: 0;
}

.match-team-flag {
    width: 48px;
    height: 34px;
    object-fit: cover;
    border-radius: 6px;
    margin: 0 auto 8px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    transition: transform 0.3s ease;
}

.match-card-pro:hover .match-team-flag {
    transform: scale(1.15);
}

.match-team-name {
    font-size: 13px;
    font-weight: 900;
    color: #111827;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.dark .match-team-name {
    color: #f9fafb;
}

.match-vs-text {
    font-size: 11px;
    font-weight: 900;
    color: #9ca3af;
    padding: 0 12px;
    letter-spacing: 1px;
}

/* Footer */
.match-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 16px;
    border-top: 1px solid rgba(0,0,0,0.06);
}

.dark .match-footer {
    border-color: rgba(255,255,255,0.08);
}

.match-time {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    font-weight: 800;
    color: #374151;
}

.dark .match-time {
    color: #d1d5db;
}

.match-restaurant {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 11px;
    font-weight: 900;
    color: #0ea5e9;
    background: rgba(14,165,233,0.1);
    padding: 6px 12px;
    border-radius: 999px;
    transition: all 0.2s ease;
}

.match-card-pro:hover .match-restaurant {
    background: #0ea5e9;
    color: white;
    transform: translateX(4px);
}

/* Entrance animation */
@keyframes cardEntrance {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.match-card-pro {
    animation: cardEntrance 0.5s ease-out backwards;
}

.match-card-pro:nth-child(1) { animation-delay: 0.05s; }
.match-card-pro:nth-child(2) { animation-delay: 0.1s; }
.match-card-pro:nth-child(3) { animation-delay: 0.15s; }
.match-card-pro:nth-child(4) { animation-delay: 0.2s; }
.match-card-pro:nth-child(5) { animation-delay: 0.25s; }
.match-card-pro:nth-child(6) { animation-delay: 0.3s; }

/* Mobile adjustments */
@media (max-width: 640px) {
    .match-banner { height: 140px; }
    .match-flag-large { width: 60px; height: 42px; }
    .match-vs-badge { font-size: 16px; padding: 6px 12px; }
    .match-content { padding: 16px; }
    .match-team-flag { width: 40px; height: 28px; }
    .match-team-name { font-size: 12px; }
    .match-date-badge { top: 12px; right: 12px; padding: 6px 10px; }
    .match-date-day { font-size: 16px; }
    .match-league-badge { top: 12px; left: 12px; font-size: 9px; padding: 4px 10px; }
}
''', encoding="utf-8")
print("[OK] static/css/match_cards.css created")
