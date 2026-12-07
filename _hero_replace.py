from pathlib import Path
from datetime import datetime
import re

p = Path("templates/landing/landing.html")

# Backup
if p.exists():
    backup = p.with_suffix(f".bak_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
    backup.write_text(p.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"[OK] Backup: {backup.name}")

c = p.read_text(encoding="utf-8")

# Tafuta hero section (kutoka <section class="hero-section"> hadi </section> ya kwanza)
pattern = re.compile(
    r'<section class="hero-section">.*?</section>',
    re.DOTALL
)

new_hero = '''<!-- ═══════════════════════════════════════════════════════════════
     HERO SECTION — Modern Premium Design
     ═══════════════════════════════════════════════════════════════ -->
<section class="hero-modern">
    <!-- Animated gradient blobs -->
    <div class="hero-blob hero-blob-1"></div>
    <div class="hero-blob hero-blob-2"></div>
    <div class="hero-blob hero-blob-3"></div>

    <!-- Dot pattern overlay -->
    <div class="hero-dots"></div>

    <div class="hero-modern-inner">

        <!-- LEFT: Text content -->
        <div class="hero-modern-content">

            <!-- Live badge -->
            <div class="hero-badge-modern">
                <span class="hero-badge-dot"></span>
                <span class="hero-badge-text">Inatumika na migahawa 50+ Tanzania</span>
            </div>

            <!-- Heading na typing animation -->
            <h1 class="hero-modern-title">
                Run Your Restaurant<br>
                <span class="hero-typing">
                    <span class="hero-typing-inner">Smarter.</span>
                </span><br>
                <span class="hero-modern-title-sub">Serve Customers Better.</span>
            </h1>

            <!-- Subheading -->
            <p class="hero-modern-subtitle">
                Manage your restaurant operations from one powerful platform.
                Accept <strong>QR code orders</strong>, manage <strong>kitchen</strong>,
                monitor <strong>sales</strong>, control <strong>inventory</strong>,
                and deliver a better customer experience.
            </p>

            <!-- CTA Buttons -->
            <div class="hero-modern-buttons">
                <a href="{% url 'request_installation' %}" class="hero-btn-primary">
                    <span class="hero-btn-shimmer"></span>
                    <span style="position:relative;z-index:1;">🚀 Request Installation</span>
                </a>
                <a href="{% url 'welcome' %}#features" class="hero-btn-secondary">
                    ✨ Explore Features
                </a>
            </div>

            <!-- Trust indicators -->
            <div class="hero-modern-trust">
                <div class="hero-trust-item">
                    <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>
                    Bila kadi ya benki
                </div>
                <div class="hero-trust-item">
                    <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>
                    Setup dakika 5
                </div>
                <div class="hero-trust-item">
                    <svg viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"/></svg>
                    Msaada 24/7
                </div>
            </div>

        </div>

        <!-- RIGHT: Hero image + floating cards -->
        <div class="hero-modern-visual">

            <!-- Glow background -->
            <div class="hero-glow"></div>

            <!-- Hero image with mask -->
            <div class="hero-image-modern">
                <img src="https://images.unsplash.com/photo-1552566626-52f8b828add9?auto=format&fit=crop&w=1000&q=85"
                     alt="Modern Restaurant powered by TanzaTech"
                     loading="eager">
            </div>

            <!-- Floating Card 1: New Order (top-left) -->
            <div class="hero-float-card hero-float-1">
                <div class="hero-float-icon" style="background:linear-gradient(135deg,#F47721,#dc2626);">🍽️</div>
                <div class="hero-float-content">
                    <p class="hero-float-label">Oda Mpya</p>
                    <p class="hero-float-value">Meza 08</p>
                </div>
                <div class="hero-float-badge">LIVE</div>
            </div>

            <!-- Floating Card 2: Revenue (bottom-right) -->
            <div class="hero-float-card hero-float-2">
                <div class="hero-float-icon" style="background:linear-gradient(135deg,#10b981,#059669);">💰</div>
                <div class="hero-float-content">
                    <p class="hero-float-label">Mauzo Leo</p>
                    <p class="hero-float-value">TZS 1.2M</p>
                </div>
            </div>

            <!-- Floating Card 3: Rating (bottom-left) -->
            <div class="hero-float-card hero-float-3">
                <div class="hero-float-icon" style="background:linear-gradient(135deg,#f59e0b,#d97706);">⭐</div>
                <div class="hero-float-content">
                    <p class="hero-float-value">4.9</p>
                    <p class="hero-float-label">Verified</p>
                </div>
            </div>

        </div>

    </div>

    <!-- Scroll indicator -->
    <div class="hero-scroll-hint">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M19 14l-7 7m0 0l-7-7m7 7V3"/>
        </svg>
    </div>
</section>'''

c = pattern.sub(new_hero, c, count=1)
p.write_text(c, encoding="utf-8")
print("[OK] Hero section replaced with modern design")
