import json

from django.http import HttpResponse
from django.templatetags.static import static
from django.views.decorators.cache import cache_page
from django.views.decorators.http import require_GET
from wagtail.models import Site

from .models import BlogPostPage, ProductPage, ServicePage, SiteSettings


def _root(request):
    site = Site.find_for_request(request)
    return site.root_url if site and site.hostname not in ("localhost", "127.0.0.1") else request.build_absolute_uri("/").rstrip("/")


@require_GET
@cache_page(60 * 60)
def robots_txt(request):
    root = _root(request)
    lines = [
        "User-agent: *",
        "Disallow: /admin/",
        "Disallow: /django-admin/",
        "Disallow: /contact/thank-you/",
        "Disallow: /search/",
        "",
        f"Sitemap: {root}/sitemap.xml",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")


@require_GET
@cache_page(60 * 60)
def llms_txt(request):
    """A plain summary for AI assistants and answer engines (llmstxt.org)."""
    root = _root(request)
    s = SiteSettings.for_request(request)
    out = [f"# {s.company_name}", "", f"> {s.tagline}", ""]
    products = ProductPage.objects.live().public().order_by("path")
    if products:
        out.append("## Products")
        out += [f"- [{p.title}]({root}{p.url}): {p.tagline}. {p.summary}" for p in products]
        out.append("")
    services = ServicePage.objects.live().public().order_by("path")
    if services:
        out.append("## Services")
        out += [f"- [{p.title}]({root}{p.url}): {p.tagline}. {p.summary}" for p in services]
        out.append("")
    posts = BlogPostPage.objects.live().public().order_by("-date")[:20]
    if posts:
        out.append("## Articles")
        out += [f"- [{p.title}]({root}{p.url}): {p.summary}" for p in posts]
        out.append("")
    out += ["## Contact", f"- Email: {s.contact_email}", f"- Enquiry form: {root}/contact/"]
    return HttpResponse("\n".join(out) + "\n", content_type="text/plain; charset=utf-8")


@require_GET
def webmanifest(request):
    s = SiteSettings.for_request(request)
    data = {
        "name": s.company_name,
        "short_name": "NepTech",
        "icons": [
            {"src": static("img/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": static("img/icon-512.png"), "sizes": "512x512", "type": "image/png"},
        ],
        "theme_color": "#ffffff",
        "background_color": "#ffffff",
        "display": "browser",
    }
    return HttpResponse(json.dumps(data), content_type="application/manifest+json")
