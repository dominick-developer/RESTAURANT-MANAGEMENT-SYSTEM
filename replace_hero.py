from pathlib import Path

path = Path("templates/landing/landing.html")
content = path.read_text(encoding="utf-8")

# Find markers
start_marker = "<!-- ═══ HERO ═══ -->"
end_marker = "<!-- ═══ FEATURES ═══ -->"

# Also try alternative marker
if start_marker not in content:
    start_marker = "<section class=\"hero-section\">"
    end_marker = "<!-- ═══ FEATURES ═══ -->"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("[ERROR] Markers hazipatikani")
    print("  start:", start_marker, "->", start_idx)
    print("  end:", end_marker, "->", end_idx)
    exit(1)

new_hero = '''<!-- ═══ HERO – Full-Width Cover ═══ -->
<section class="hero-section">

    <!-- Cover image background -->
    <div class="hero-cover-bg">
        <img src="https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?auto=format&fit=crop&w=2400&q=90"
             alt="Modern restaurant powered by TanzaTech Solutions"
             loading="eager">
    </div>

    <!-- Content -->
    <div class="hero-inner">
        <div class="hero-content">

            <div class="hero-eyebrow">Powered by TanzaTech Solutions</div>

            <h1>Run Your Restaurant Smarter.<br>Serve Your Customers Better.</h1>

            <p>Manage your restaurant operations from one powerful digital platform. Accept QR code orders, manage kitchen activities, monitor sales, control inventory, manage staff and deliver a better customer experience.</p>

            <div class="hero-buttons">
                <a href="{% url 'request_installation' %}" class="btn-main">&#128640; Request System Installation</a>
                <a href="{% url 'welcome' %}#features" class="btn-secondary">Explore Features</a>
            </div>

        </div>
    </div>

    <!-- Floating stats bar -->
    <div class="hero-stats">
        <div class="hero-stat">
            <div>
                <div class="hero-stat-value">&#10003; Live</div>
                <div class="hero-stat-label">Restaurants</div>
            </div>
        </div>
        <div class="hero-stat">
            <div>
                <div class="hero-stat-value">100%</div>
                <div class="hero-stat-label">Digital Ordering</div>
            </div>
        </div>
        <div class="hero-stat">
            <div>
                <div class="hero-stat-value">24/7</div>
                <div class="hero-stat-label">Availability</div>
            </div>
        </div>
        <div class="hero-stat">
            <div>
                <div class="hero-stat-value">TZS</div>
                <div class="hero-stat-label">All Payments</div>
            </div>
        </div>
    </div>

</section>

'''

content = content[:start_idx] + new_hero + content[end_idx:]
path.write_text(content, encoding="utf-8")
print("[OK] Hero replaced successfully")