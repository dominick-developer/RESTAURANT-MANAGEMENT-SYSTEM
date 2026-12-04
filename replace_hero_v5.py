from pathlib import Path

path = Path("templates/landing/landing.html")
content = path.read_text(encoding="utf-8")

start_marker = "<!-- ═══ HERO"
end_marker = "<!-- ═══ FEATURES ═══ -->"

start_idx = content.find(start_marker)
end_idx = content.find(end_marker)

if start_idx == -1 or end_idx == -1:
    print("[ERROR] Markers hazipatikani")
    print("  start:", start_idx, "end:", end_idx)
    exit(1)

new_hero = '''<!-- ═══ HERO – Editorial Premium ═══ -->
<section class="hero-section">

    <!-- Decorative corner marks -->
    <div class="hero-corner hero-corner-tl"></div>
    <div class="hero-corner hero-corner-br"></div>

    <div class="hero-inner">

        <!-- LEFT: Content -->
        <div class="hero-content">

            <div class="hero-overline">Restaurant Management Platform</div>

            <h1>Run your restaurant <em>smarter</em>. Serve your customers <em>better</em>.</h1>

            <p>Manage your restaurant operations from one powerful digital platform. Accept QR code orders, manage kitchen activities, monitor sales, control inventory, manage staff and deliver a better customer experience.</p>

            <div class="hero-buttons">
                <a href="{% url 'request_installation' %}" class="btn-main">Request Installation</a>
                <a href="{% url 'welcome' %}#features" class="btn-secondary">Explore Features</a>
            </div>

            <div class="hero-trust">
                <div class="hero-trust-stars">&#9733;&#9733;&#9733;&#9733;&#9733;</div>
                <div class="hero-trust-text">
                    Trusted by <strong>25+ restaurants</strong><br>
                    across Tanzania
                </div>
            </div>

        </div>

        <!-- RIGHT: Image collage -->
        <div class="hero-visual">

            <div class="hero-image-main">
                <img src="https://images.unsplash.com/photo-1414235077428-338989a2e8c0?auto=format&fit=crop&w=1200&q=85"
                     alt="Elegant restaurant interior"
                     loading="eager">
                <div class="hero-image-badge-v5">Live Kitchen</div>
            </div>

            <div class="hero-image-inset">
                <img src="https://images.unsplash.com/photo-1556910103-1c02745aae4d?auto=format&fit=crop&w=600&q=85"
                     alt="Chef preparing food"
                     loading="lazy">
            </div>

        </div>

    </div>

</section>

'''

content = content[:start_idx] + new_hero + content[end_idx:]
path.write_text(content, encoding="utf-8")
print("[OK] Hero HTML imebadilishwa - editorial premium")