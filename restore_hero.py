from pathlib import Path

path = Path("templates/landing/landing.html")
content = path.read_text(encoding="utf-8")

# Find markers
start_marker = "<!-- ═══ HERO"
end_marker = "<!-- ═══ FEATURES ═══ -->"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("[ERROR] Markers hazipatikani")
    exit(1)

new_hero = '''<!-- ═══ HERO ═══ -->
<section class="hero-section">
    <div class="hero-inner">

        <!-- Left: Content -->
        <div class="hero-content">
            <h1>Run Your Restaurant Smarter. Serve Your Customers Better.</h1>
            <p>Manage your restaurant operations from one powerful digital platform. Accept QR code orders, manage kitchen activities, monitor sales, control inventory, manage staff and deliver a better customer experience.</p>
            <div class="hero-buttons">
                <a href="{% url 'request_installation' %}" class="btn-main">&#128640; Request System Installation</a>
                <a href="{% url 'welcome' %}#features" class="btn-secondary">Explore Features</a>
            </div>
        </div>

        <!-- Right: Cover Image -->
        <div class="hero-cover">
            <img src="https://images.unsplash.com/photo-1552566626-52f8b828add9?auto=format&fit=crop&w=1200&q=85"
                 alt="Modern restaurant powered by TanzaTech Solutions"
                 loading="eager">
            <div class="hero-cover-badge">
                <span class="hero-cover-badge-dot"></span>
                <div>
                    <div class="hero-cover-badge-text">Live Restaurant</div>
                    <div class="hero-cover-badge-sub">Powered by TanzaTech</div>
                </div>
            </div>
        </div>

    </div>
</section>

'''

content = content[:start_idx] + new_hero + content[end_idx:]
path.write_text(content, encoding="utf-8")
print("[OK] Hero HTML imerudishwa - blue with cover image")