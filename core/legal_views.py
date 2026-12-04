"""Legal pages: Terms, Privacy, Acceptance gate."""
from pathlib import Path
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.utils import timezone
import markdown
import re

DOCS_DIR = Path(settings.BASE_DIR) / "docs"
CURRENT_VERSION = "1.0"


def _parse_markdown(filename):
    """Parse markdown into structure: header + sections (each h2 + content)."""
    file_path = DOCS_DIR / filename
    if not file_path.exists():
        return {
            "header_html": "<p>Document not yet available.</p>",
            "sections": [],
        }

    text = file_path.read_text(encoding="utf-8")

    # Split by h2 (## heading)
    # First, extract the top h1 and intro
    parts = re.split(r'^## ', text, flags=re.MULTILINE)

    header_md = parts[0]  # Everything before first ##
    sections = []

    for i, section_md in enumerate(parts[1:], 1):
        lines = section_md.split('\n', 1)
        title = lines[0].strip()
        body = lines[1] if len(lines) > 1 else ""

        # Clean up title (remove leading numbers like "1. INTRODUCTION" -> "INTRODUCTION")
        clean_title = re.sub(r'^\d+\.\s*', '', title)

        section_html = markdown.markdown(
            body,
            extensions=["extra", "sane_lists"],
        )

        sections.append({
            "num": i,
            "title": clean_title,
            "html": section_html,
        })

    # Render header markdown
    header_html = markdown.markdown(header_md, extensions=["extra", "sane_lists"])

    return {
        "header_html": header_html,
        "sections": sections,
    }


def terms_view(request):
    parsed = _parse_markdown("terms.md")
    return render(request, "legal/legal_page.html", {
        "title": "Masharti ya Matumizi",
        "subtitle": "Terms and Conditions",
        "header_html": parsed["header_html"],
        "sections": parsed["sections"],
        "version": CURRENT_VERSION,
        "is_terms": True,
    })


def privacy_view(request):
    parsed = _parse_markdown("privacy.md")
    return render(request, "legal/legal_page.html", {
        "title": "Sera ya Faragha",
        "subtitle": "Privacy Policy",
        "header_html": parsed["header_html"],
        "sections": parsed["sections"],
        "version": CURRENT_VERSION,
        "is_terms": False,
    })


@login_required
def accept_terms_view(request):
    """Gate that forces acceptance before using the system."""
    if request.user.terms_accepted_at:
        return redirect("home")

    if request.method == "POST":
        if request.POST.get("accept_all") == "yes":
            request.user.terms_accepted_at = timezone.now()
            request.user.terms_version = CURRENT_VERSION
            request.user.save(update_fields=["terms_accepted_at", "terms_version"])
            return redirect("home")

    terms_parsed = _parse_markdown("terms.md")
    privacy_parsed = _parse_markdown("privacy.md")

    return render(request, "legal/accept.html", {
        "terms_sections": terms_parsed["sections"],
        "privacy_sections": privacy_parsed["sections"],
        "version": CURRENT_VERSION,
    })