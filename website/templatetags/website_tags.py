import json

from django import template
from django.templatetags.static import static
from django.utils.html import format_html, strip_tags
from django.utils.safestring import mark_safe

from website.models import (
    BlogIndexPage,
    BlogPostPage,
    ContactPage,
    ProductIndexPage,
    ProductPage,
    ServiceIndexPage,
    ServicePage,
    SiteSettings,
)

register = template.Library()


@register.simple_tag
def nav_products():
    return ProductPage.objects.live().public().order_by("path")


@register.simple_tag
def nav_services():
    return ServicePage.objects.live().public().order_by("path")


@register.simple_tag
def page_url(kind):
    model = {
        "contact": ContactPage,
        "products": ProductIndexPage,
        "services": ServiceIndexPage,
        "blog": BlogIndexPage,
    }[kind]
    page = model.objects.live().first()
    return page.url if page else "/"


@register.simple_tag
def standard_page_url(slug):
    from website.models import StandardPage

    page = StandardPage.objects.live().filter(slug=slug).first()
    return page.url if page else ""


@register.simple_tag
def icon(name, cls="icon"):
    return format_html('<svg class="{}" aria-hidden="true"><use href="#i-{}"></use></svg>', cls, name)


def _abs(request, url):
    return request.build_absolute_uri(url) if url and url.startswith("/") else url


def _image_url(request, image, spec="fill-1200x630"):
    if not image:
        return ""
    return _abs(request, image.get_rendition(spec).url)


@register.simple_tag(takes_context=True)
def share_image_url(context, page=None):
    request = context["request"]
    img = getattr(page, "share_image", None) or getattr(page, "cover", None) or getattr(page, "screenshot", None)
    if not img:
        img = SiteSettings.for_request(request).default_share_image
    return _image_url(request, img) or request.build_absolute_uri(static("img/og-default.png"))


def _faq(items):
    qa = [
        {
            "@type": "Question",
            "name": b.value["question"],
            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(str(b.value["answer"]))},
        }
        for b in items
    ]
    return {"@type": "FAQPage", "mainEntity": qa} if qa else None


@register.simple_tag(takes_context=True)
def json_ld(context, page=None):
    """One JSON-LD @graph per page: organisation, website, breadcrumbs and what the page is about."""
    request = context["request"]
    s = SiteSettings.for_request(request)
    root = request.build_absolute_uri("/").rstrip("/")
    org_id = root + "/#organization"

    org = {
        "@type": "Organization",
        "@id": org_id,
        "name": s.company_name,
        "url": root + "/",
        "logo": root + static("img/logo-mark.png"),
        "email": s.contact_email,
        "description": s.tagline,
    }
    if s.phone:
        org["telephone"] = s.phone
    if s.social_links:
        org["sameAs"] = s.social_links
    if s.address:
        org["address"] = {"@type": "PostalAddress", "streetAddress": s.address.replace("\n", ", ")}
        if s.country_code:
            org["address"]["addressCountry"] = s.country_code
    graph = [org, {"@type": "WebSite", "@id": root + "/#website", "url": root + "/", "name": s.company_name, "publisher": {"@id": org_id}}]

    if page is not None and getattr(page, "depth", 0) > 2:
        crumbs = []
        for i, anc in enumerate(page.get_ancestors(inclusive=True).filter(depth__gte=2), start=1):
            crumbs.append({"@type": "ListItem", "position": i, "name": anc.title, "item": _abs(request, anc.url)})
        graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})

    if page is not None:
        url = _abs(request, page.url)
        if isinstance(page, ProductPage):
            app = {
                "@type": "SoftwareApplication",
                "name": page.title,
                "url": url,
                "description": page.summary,
                "applicationCategory": "BusinessApplication",
                "operatingSystem": "Web browser",
                "publisher": {"@id": org_id},
                "audience": {"@type": "BusinessAudience", "name": page.audience},
            }
            if page.screenshot:
                app["screenshot"] = _image_url(request, page.screenshot, "max-1600x1000")
            graph.append(app)
        elif isinstance(page, ServicePage):
            graph.append(
                {
                    "@type": "Service",
                    "name": page.title,
                    "url": url,
                    "description": page.summary,
                    "provider": {"@id": org_id},
                    "serviceType": page.tagline,
                    "areaServed": "Worldwide",
                }
            )
        elif isinstance(page, BlogPostPage):
            post = {
                "@type": "BlogPosting",
                "headline": page.title,
                "description": page.summary,
                "url": url,
                "mainEntityOfPage": url,
                "datePublished": page.date.isoformat(),
                "dateModified": (page.last_published_at or page.first_published_at).date().isoformat()
                if (page.last_published_at or page.first_published_at)
                else page.date.isoformat(),
                "author": {"@type": "Organization", "name": page.author, "url": root + "/"},
                "publisher": {"@id": org_id},
            }
            if page.cover:
                post["image"] = _image_url(request, page.cover)
            graph.append(post)
        faqs = getattr(page, "faqs", None)
        if faqs:
            faq = _faq(faqs)
            if faq:
                graph.append(faq)

    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    data = data.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(f'<script type="application/ld+json">{data}</script>')
