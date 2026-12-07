from pathlib import Path

p = Path("static/css/landing.css")
c = p.read_text(encoding="utf-8")

if "hero-modern" in c:
    print("[SKIP] Hero modern CSS already exists")
    raise SystemExit(0)

css = '''

/* ═══════════════════════════════════════════════════════════════
   HERO SECTION — Modern Premium Design
   ═══════════════════════════════════════════════════════════════ */
.hero-modern {
    position: relative;
    overflow: hidden;
    padding: 80px 20px 100px;
    background: linear-gradient(135deg, #142B45 0%, #0f1e30 40%, #1e3a5f 100%);
    color: white;
}

/* Decorative blobs */
.hero-blob {
    position: absolute;
    border-radius: 50%;
    filter: blur(80px);
    opacity: 0.4;
    pointer-events: none;
}
.hero-blob-1 {
    width: 400px; height: 400px;
    background: #F47721;
    top: -100px; left: -100px;
    animation: heroBlobFloat 8s ease-in-out infinite;
}
.hero-blob-2 {
    width: 350px; height: 350px;
    background: #ec4899;
    bottom: -80px; right: -80px;
    animation: heroBlobFloat 10s ease-in-out infinite reverse;
}
.hero-blob-3 {
    width: 300px; height: 300px;
    background: #a855f7;
    top: 40%; right: 20%;
    opacity: 0.25;
    animation: heroBlobFloat 12s ease-in-out infinite;
}

@keyframes heroBlobFloat {
    0%, 100% { transform: translate(0, 0) scale(1); }
    50% { transform: translate(30px, -30px) scale(1.1); }
}

/* Dot pattern */
.hero-dots {
    position: absolute;
    inset: 0;
    opacity: 0.08;
    background-image: radial-gradient(circle, white 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none;
}

/* Inner container */
.hero-modern-inner {
    position: relative;
    z-index: 10;
    max-width: 1200px;
    margin: 0 auto;
    display: grid;
    grid-template-columns: 1fr;
    gap: 48px;
    align-items: center;
}

@media (min-width: 1024px) {
    .hero-modern-inner {
        grid-template-columns: 1.1fr 1fr;
        gap: 60px;
    }
}

/* ── LEFT: Content ── */
.hero-modern-content { text-align: center; }

@media (min-width: 1024px) {
    .hero-modern-content { text-align: left; }
}

.hero-badge-modern {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(255,255,255,0.12);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.2);
    padding: 8px 16px;
    border-radius: 999px;
    margin-bottom: 24px;
    animation: heroFadeUp 0.8s ease-out;
}
.hero-badge-dot {
    width: 8px; height: 8px;
    background: #10b981;
    border-radius: 50%;
    box-shadow: 0 0 0 0 rgba(16,185,129,0.7);
    animation: heroPulse 2s infinite;
}
.hero-badge-text {
    font-size: 12px;
    font-weight: 700;
    color: rgba(255,255,255,0.9);
}

@keyframes heroPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(16,185,129,0.7); }
    50% { box-shadow: 0 0 0 8px rgba(16,185,129,0); }
}

.hero-modern-title {
    font-size: clamp(32px, 6vw, 68px);
    font-weight: 900;
    line-height: 1.05;
    letter-spacing: -0.02em;
    margin: 0 0 24px;
    animation: heroFadeUp 0.8s ease-out 0.1s backwards;
}

.hero-modern-title-sub {
    font-size: 0.5em;
    font-weight: 700;
    color: rgba(255,255,255,0.85);
    display: block;
    margin-top: 8px;
}

/* Typing animation */
.hero-typing {
    position: relative;
    display: inline-block;
    min-width: 240px;
}
@media (min-width: 768px) {
    .hero-typing { min-width: 340px; }
}
@media (min-width: 1024px) {
    .hero-typing { min-width: 420px; }
}
.hero-typing-inner {
    display: inline-block;
    background: linear-gradient(90deg, #F47721 0%, #fbbf24 50%, #F47721 100%);
    background-size: 200% 100%;
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: heroShimmer 3s linear infinite;
    border-right: 4px solid #F47721;
    padding-right: 8px;
    animation: heroShimmer 3s linear infinite, heroBlink 0.8s step-end infinite;
}

@keyframes heroShimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}
@keyframes heroBlink {
    50% { border-color: transparent; }
}

.hero-modern-subtitle {
    font-size: 16px;
    line-height: 1.7;
    color: rgba(255,255,255,0.8);
    max-width: 560px;
    margin: 0 auto 32px;
    animation: heroFadeUp 0.8s ease-out 0.2s backwards;
}

@media (min-width: 1024px) {
    .hero-modern-subtitle { margin-left: 0; margin-right: 0; font-size: 17px; }
}

.hero-modern-subtitle strong {
    color: white;
    font-weight: 700;
}

/* CTA Buttons */
.hero-modern-buttons {
    display: flex;
    flex-wrap: wrap;
    gap: 12px;
    justify-content: center;
    margin-bottom: 32px;
    animation: heroFadeUp 0.8s ease-out 0.3s backwards;
}

@media (min-width: 1024px) {
    .hero-modern-buttons { justify-content: flex-start; }
}

.hero-btn-primary {
    position: relative;
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 16px 32px;
    background: linear-gradient(90deg, #F47721 0%, #ec4899 50%, #F47721 100%);
    background-size: 200% 100%;
    color: white;
    font-weight: 900;
    font-size: 15px;
    border-radius: 16px;
    text-decoration: none;
    box-shadow: 0 20px 40px -12px rgba(244,119,33,0.4);
    overflow: hidden;
    transition: transform 0.3s;
    animation: heroShimmer 3s linear infinite;
}
.hero-btn-primary:hover {
    transform: translateY(-2px) scale(1.03);
    box-shadow: 0 24px 48px -12px rgba(244,119,33,0.5);
}
.hero-btn-shimmer {
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
    animation: heroBtnShimmer 2s infinite;
}
@keyframes heroBtnShimmer {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(100%); }
}

.hero-btn-secondary {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 16px 32px;
    background: rgba(255,255,255,0.1);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.25);
    color: white;
    font-weight: 700;
    font-size: 15px;
    border-radius: 16px;
    text-decoration: none;
    transition: all 0.2s;
}
.hero-btn-secondary:hover {
    background: rgba(255,255,255,0.2);
    transform: translateY(-2px);
}

/* Trust indicators */
.hero-modern-trust {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
    justify-content: center;
    font-size: 12px;
    color: rgba(255,255,255,0.65);
    font-weight: 600;
    animation: heroFadeUp 0.8s ease-out 0.4s backwards;
}

@media (min-width: 1024px) {
    .hero-modern-trust { justify-content: flex-start; }
}

.hero-trust-item {
    display: flex;
    align-items: center;
    gap: 6px;
}
.hero-trust-item svg {
    width: 16px;
    height: 16px;
    color: #10b981;
    flex-shrink: 0;
}

/* ── RIGHT: Visual ── */
.hero-modern-visual {
    position: relative;
    height: 400px;
    display: flex;
    align-items: center;
    justify-content: center;
}

@media (min-width: 768px) {
    .hero-modern-visual { height: 500px; }
}
@media (min-width: 1024px) {
    .hero-modern-visual { height: 600px; }
}

.hero-glow {
    position: absolute;
    inset: 0;
    background: radial-gradient(circle at center, rgba(244,119,33,0.4) 0%, transparent 70%);
    filter: blur(40px);
    animation: heroGlowPulse 4s ease-in-out infinite;
}
@keyframes heroGlowPulse {
    0%, 100% { opacity: 0.5; transform: scale(1); }
    50% { opacity: 0.8; transform: scale(1.1); }
}

.hero-image-modern {
    position: relative;
    width: 100%;
    height: 100%;
    border-radius: 32px;
    overflow: hidden;
    box-shadow: 0 30px 60px -12px rgba(0,0,0,0.5);
    -webkit-mask-image: radial-gradient(ellipse at center, black 50%, transparent 90%);
    mask-image: radial-gradient(ellipse at center, black 50%, transparent 90%);
}

.hero-image-modern img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    transition: transform 0.6s ease;
}
.hero-image-modern:hover img { transform: scale(1.05); }

/* Floating cards */
.hero-float-card {
    position: absolute;
    display: flex;
    align-items: center;
    gap: 10px;
    background: rgba(255,255,255,0.15);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid rgba(255,255,255,0.25);
    padding: 12px 16px;
    border-radius: 16px;
    box-shadow: 0 20px 40px -12px rgba(0,0,0,0.4);
    z-index: 20;
    transition: transform 0.3s;
}
.hero-float-card:hover { transform: translateY(-4px) scale(1.05); }

.hero-float-1 {
    top: 8%; left: -4%;
    animation: heroFloat1 6s ease-in-out infinite;
}
.hero-float-2 {
    bottom: 18%; right: -4%;
    animation: heroFloat2 7s ease-in-out infinite;
}
.hero-float-3 {
    bottom: 4%; left: 8%;
    animation: heroFloat1 8s ease-in-out infinite 1.5s;
}

@media (min-width: 1024px) {
    .hero-float-1 { left: -8%; top: 12%; }
    .hero-float-2 { right: -8%; }
    .hero-float-3 { left: 12%; }
}

@keyframes heroFloat1 {
    0%, 100% { transform: translateY(0) rotate(-2deg); }
    50% { transform: translateY(-12px) rotate(2deg); }
}
@keyframes heroFloat2 {
    0%, 100% { transform: translateY(0) rotate(3deg); }
    50% { transform: translateY(-16px) rotate(-2deg); }
}

.hero-float-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 20px;
    flex-shrink: 0;
}

.hero-float-content { min-width: 0; }

.hero-float-label {
    font-size: 10px;
    font-weight: 800;
    color: rgba(255,255,255,0.6);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 0;
    line-height: 1.2;
}

.hero-float-value {
    font-size: 14px;
    font-weight: 900;
    color: white;
    margin: 0;
    line-height: 1.2;
}

.hero-float-badge {
    font-size: 9px;
    font-weight: 900;
    background: #10b981;
    color: white;
    padding: 3px 8px;
    border-radius: 999px;
    margin-left: auto;
    animation: heroPulse 2s infinite;
}

/* Scroll hint */
.hero-scroll-hint {
    position: absolute;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    color: rgba(255,255,255,0.5);
    animation: heroBounce 2s infinite;
    cursor: pointer;
}
.hero-scroll-hint svg { width: 24px; height: 24px; }

@keyframes heroBounce {
    0%, 100% { transform: translate(-50%, 0); }
    50% { transform: translate(-50%, 8px); }
}

/* Entry animations */
@keyframes heroFadeUp {
    from { opacity: 0; transform: translateY(24px); }
    to { opacity: 1; transform: translateY(0); }
}

/* Mobile adjustments */
@media (max-width: 640px) {
    .hero-modern { padding: 48px 16px 64px; }
    .hero-modern-title { font-size: 36px; }
    .hero-btn-primary,
    .hero-btn-secondary { width: 100%; justify-content: center; padding: 14px 24px; }
    .hero-float-1 { left: 0; }
    .hero-float-2 { right: 0; }
    .hero-float-3 { left: 4%; }
    .hero-float-card { padding: 10px 12px; }
    .hero-float-icon { width: 32px; height: 32px; font-size: 16px; }
    .hero-float-value { font-size: 12px; }
}
'''

c = c.rstrip() + css
p.write_text(c, encoding="utf-8")
print("[OK] Modern hero CSS added to landing.css")
