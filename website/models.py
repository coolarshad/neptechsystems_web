import logging

from django.conf import settings
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db import models
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.utils import timezone
from wagtail import blocks
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.contrib.routable_page.models import RoutablePageMixin, path
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import RichTextField, StreamField
from wagtail.models import Page
from wagtail.search import index

from .blocks import BodyBlock, FAQBlock, FeatureBlock, StatBlock, StepBlock

logger = logging.getLogger("website")

ACCENT_CHOICES = [
    ("amber", "Amber"),
    ("blue", "Blue"),
    ("green", "Green"),
    ("violet", "Violet"),
    ("teal", "Teal"),
]


# --------------------------------------------------------------------------- settings


@register_setting(icon="cog")
class SiteSettings(BaseSiteSetting):
    company_name = models.CharField(max_length=100, default="NepTech Systems")
    tagline = models.CharField(max_length=200, default="Business software that fits how you work")
    contact_email = models.EmailField(default="info@neptechsystems.com")
    phone = models.CharField(max_length=40, blank=True)
    whatsapp = models.CharField(
        max_length=20, blank=True, help_text="Digits only with country code, e.g. 9779800000000"
    )
    address = models.TextField(blank=True, help_text="Shown in the footer and on the contact page")
    country_code = models.CharField(
        max_length=2, blank=True, help_text="Two-letter country code for search engines, e.g. NP"
    )
    linkedin = models.URLField(blank=True)
    facebook = models.URLField(blank=True)
    x_twitter = models.URLField("X / Twitter", blank=True)
    github = models.URLField(blank=True)
    youtube = models.URLField(blank=True)

    enquiry_recipients = models.CharField(
        max_length=500,
        blank=True,
        help_text="Comma-separated emails that receive every enquiry. Empty: the contact email above.",
    )
    send_auto_reply = models.BooleanField(
        default=True, help_text="Email the person who submitted the form to confirm we received it"
    )

    google_site_verification = models.CharField(
        max_length=100, blank=True, help_text="Content of the Google Search Console verification meta tag"
    )
    bing_site_verification = models.CharField(max_length=100, blank=True)
    ga4_measurement_id = models.CharField(
        "GA4 measurement ID", max_length=20, blank=True, help_text="e.g. G-XXXXXXX. Empty: no analytics."
    )
    default_share_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Used when a page has no share image of its own (1200×630 works best)",
    )

    panels = [
        MultiFieldPanel(
            [FieldPanel("company_name"), FieldPanel("tagline"), FieldPanel("country_code")], "Company"
        ),
        MultiFieldPanel(
            [FieldPanel("contact_email"), FieldPanel("phone"), FieldPanel("whatsapp"), FieldPanel("address")],
            "Contact details",
        ),
        MultiFieldPanel(
            [FieldPanel("enquiry_recipients"), FieldPanel("send_auto_reply")], "Enquiry form"
        ),
        MultiFieldPanel(
            [
                FieldPanel("linkedin"),
                FieldPanel("facebook"),
                FieldPanel("x_twitter"),
                FieldPanel("github"),
                FieldPanel("youtube"),
            ],
            "Social profiles",
        ),
        MultiFieldPanel(
            [
                FieldPanel("google_site_verification"),
                FieldPanel("bing_site_verification"),
                FieldPanel("ga4_measurement_id"),
                FieldPanel("default_share_image"),
            ],
            "SEO & analytics",
        ),
    ]

    class Meta:
        verbose_name = "Site settings"

    @property
    def recipients(self):
        emails = [e.strip() for e in self.enquiry_recipients.split(",") if e.strip()]
        if emails:
            return emails
        if self.contact_email:
            return [self.contact_email]
        return settings.ENQUIRY_RECIPIENTS

    @property
    def social_links(self):
        return [u for u in (self.linkedin, self.facebook, self.x_twitter, self.github, self.youtube) if u]


# --------------------------------------------------------------------------- enquiries


class Enquiry(models.Model):
    STATUS_CHOICES = [("new", "New"), ("contacted", "Contacted"), ("closed", "Closed"), ("spam", "Spam")]

    created_at = models.DateTimeField(default=timezone.now, db_index=True)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True)
    company = models.CharField(max_length=160, blank=True)
    country = models.CharField(max_length=80, blank=True)
    interest = models.CharField("Interested in", max_length=120)
    message = models.TextField()
    source_url = models.CharField(max_length=500, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    emailed = models.BooleanField(default=False, help_text="The notification email was sent")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    notes = models.TextField(blank=True, help_text="Internal notes")

    panels = [
        FieldPanel("status"),
        FieldPanel("notes"),
        MultiFieldPanel(
            [
                FieldPanel("name", read_only=True),
                FieldPanel("email", read_only=True),
                FieldPanel("phone", read_only=True),
                FieldPanel("company", read_only=True),
                FieldPanel("country", read_only=True),
                FieldPanel("interest", read_only=True),
                FieldPanel("message", read_only=True),
                FieldPanel("source_url", read_only=True),
                FieldPanel("created_at", read_only=True),
                FieldPanel("emailed", read_only=True),
            ],
            "Enquiry",
        ),
    ]

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "enquiries"

    def __str__(self):
        return f"{self.name} – {self.interest} ({self.created_at:%Y-%m-%d})"


# --------------------------------------------------------------------------- page base


class SeoPage(Page):
    """Fields every public page shares: a share image and an opt-out from search."""

    share_image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Image shown when the page is shared on social media (1200×630)",
    )
    noindex = models.BooleanField(
        "Hide from search engines", default=False, help_text="Adds noindex and leaves the page out of the sitemap"
    )

    promote_panels = Page.promote_panels + [
        MultiFieldPanel([FieldPanel("share_image"), FieldPanel("noindex")], "SEO extras")
    ]

    class Meta:
        abstract = True

    def get_sitemap_urls(self, request=None):
        if self.noindex:
            return []
        return super().get_sitemap_urls(request)

    @property
    def meta_description(self):
        return self.search_description or getattr(self, "summary", "") or ""


# --------------------------------------------------------------------------- home


class HomePage(SeoPage):
    hero_eyebrow = models.CharField(max_length=80, default="Software products & custom development")
    hero_title = models.CharField(max_length=160)
    hero_text = models.TextField()
    hero_primary_text = models.CharField(max_length=40, default="Explore products")
    hero_secondary_text = models.CharField(max_length=40, default="Book a free demo")
    stats = StreamField([("stat", StatBlock())], blank=True, use_json_field=True)
    products_title = models.CharField(max_length=120, default="Products built for real operations")
    products_intro = models.TextField(blank=True)
    why_title = models.CharField(max_length=120, default="Why teams choose NepTech")
    why = StreamField([("feature", FeatureBlock())], blank=True, use_json_field=True)
    process_title = models.CharField(max_length=120, default="How we work with you")
    process = StreamField([("step", StepBlock())], blank=True, use_json_field=True)
    faqs = StreamField([("faq", FAQBlock())], blank=True, use_json_field=True)
    cta_title = models.CharField(max_length=120, default="Let's talk about your business")
    cta_text = models.TextField(blank=True)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("hero_eyebrow"),
                FieldPanel("hero_title"),
                FieldPanel("hero_text"),
                FieldPanel("hero_primary_text"),
                FieldPanel("hero_secondary_text"),
            ],
            "Hero",
        ),
        FieldPanel("stats"),
        MultiFieldPanel([FieldPanel("products_title"), FieldPanel("products_intro")], "Products section"),
        MultiFieldPanel([FieldPanel("why_title"), FieldPanel("why")], "Why us"),
        MultiFieldPanel([FieldPanel("process_title"), FieldPanel("process")], "Process"),
        FieldPanel("faqs"),
        MultiFieldPanel([FieldPanel("cta_title"), FieldPanel("cta_text")], "Closing call to action"),
    ]

    parent_page_types = ["wagtailcore.Page"]
    max_count = 1

    @property
    def summary(self):
        return self.hero_text

    def get_context(self, request, *args, **kwargs):
        ctx = super().get_context(request, *args, **kwargs)
        ctx["products"] = ProductPage.objects.live().public().specific().order_by("path")
        ctx["services"] = ServicePage.objects.live().public().specific().order_by("path")
        ctx["posts"] = BlogPostPage.objects.live().public().order_by("-date")[:3]
        return ctx


# --------------------------------------------------------------------------- products & services


class OfferingPage(SeoPage):
    """Shared layout for products and services."""

    tagline = models.CharField(max_length=160, help_text="One line under the name")
    summary = models.TextField(help_text="Two or three sentences. Used on cards and as the default meta description.")
    accent = models.CharField(max_length=10, choices=ACCENT_CHOICES, default="blue")
    icon = models.CharField(max_length=20, default="layers", help_text="Icon name, e.g. drop, car, leaf, code")
    screenshot = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Optional screenshot for the hero (16:10 works best). Empty: an illustrated preview.",
    )
    highlights = StreamField(
        [("item", blocks.CharBlock(max_length=120))], blank=True, use_json_field=True,
        help_text="Short bullet points shown in the hero",
    )
    problem_title = models.CharField(max_length=160, blank=True)
    problem_text = RichTextField(blank=True, features=["bold", "italic", "link", "ul"])
    features_title = models.CharField(max_length=160, default="Everything in one place")
    features = StreamField([("feature", FeatureBlock())], blank=True, use_json_field=True)
    steps_title = models.CharField(max_length=160, default="How it works")
    steps = StreamField([("step", StepBlock())], blank=True, use_json_field=True)
    body = StreamField(BodyBlock(), blank=True, use_json_field=True, help_text="Any extra sections")
    faqs = StreamField([("faq", FAQBlock())], blank=True, use_json_field=True)
    cta_title = models.CharField(max_length=160, default="See it with your own data")
    cta_text = models.TextField(blank=True)
    cta_button = models.CharField(max_length=40, default="Book a free demo")

    search_fields = Page.search_fields + [
        index.SearchField("tagline"),
        index.SearchField("summary"),
        index.SearchField("features"),
    ]

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("tagline"),
                FieldPanel("summary"),
                FieldPanel("accent"),
                FieldPanel("icon"),
                FieldPanel("screenshot"),
                FieldPanel("highlights"),
            ],
            "Hero",
        ),
        MultiFieldPanel([FieldPanel("problem_title"), FieldPanel("problem_text")], "The problem"),
        MultiFieldPanel([FieldPanel("features_title"), FieldPanel("features")], "Features"),
        MultiFieldPanel([FieldPanel("steps_title"), FieldPanel("steps")], "How it works"),
        FieldPanel("body"),
        FieldPanel("faqs"),
        MultiFieldPanel([FieldPanel("cta_title"), FieldPanel("cta_text"), FieldPanel("cta_button")], "Call to action"),
    ]

    class Meta:
        abstract = True

    def get_context(self, request, *args, **kwargs):
        from .forms import EnquiryForm

        ctx = super().get_context(request, *args, **kwargs)
        ctx["enquiry_form"] = EnquiryForm(initial={"interest": self.slug})
        others = list(ProductPage.objects.live().public().exclude(pk=self.pk).order_by("path"))
        others += list(ServicePage.objects.live().public().exclude(pk=self.pk).order_by("path"))
        ctx["siblings"] = others[:3]
        return ctx


class ProductPage(OfferingPage):
    STATUS_CHOICES = [
        ("available", "Available now"),
        ("early_access", "Early access"),
        ("pilot", "Pilot programme"),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="available")
    audience = models.CharField(max_length=160, help_text="Who it is for, e.g. 'Specialty petrochemical traders'")
    region = models.CharField(max_length=120, blank=True, help_text="e.g. Nepal, DACH, Worldwide")
    pricing_text = RichTextField(blank=True, features=["bold", "italic", "link", "ul"])
    app_url = models.URLField(blank=True, help_text="Sign-in or sign-up link of the product, if public")

    content_panels = OfferingPage.content_panels + [
        MultiFieldPanel(
            [FieldPanel("status"), FieldPanel("audience"), FieldPanel("region"), FieldPanel("app_url")],
            "Product details",
        ),
        FieldPanel("pricing_text"),
    ]

    parent_page_types = ["website.ProductIndexPage"]
    subpage_types = []
    template = "website/offering_page.html"

    kind = "product"


class ServicePage(OfferingPage):
    technologies = models.CharField(
        max_length=300, blank=True, help_text="Comma-separated, e.g. Python, Django, React, PostgreSQL"
    )

    content_panels = OfferingPage.content_panels + [FieldPanel("technologies")]

    parent_page_types = ["website.ServiceIndexPage"]
    subpage_types = []
    template = "website/offering_page.html"

    kind = "service"

    @property
    def technology_list(self):
        return [t.strip() for t in self.technologies.split(",") if t.strip()]


class IndexPage(SeoPage):
    intro = models.TextField(blank=True)
    content_panels = Page.content_panels + [FieldPanel("intro")]
    parent_page_types = ["website.HomePage"]
    max_count = 1
    template = "website/listing_page.html"

    class Meta:
        abstract = True

    @property
    def summary(self):
        return self.intro

    def get_context(self, request, *args, **kwargs):
        ctx = super().get_context(request, *args, **kwargs)
        ctx["items"] = self.get_children().live().public().specific()
        return ctx


class ProductIndexPage(IndexPage):
    subpage_types = ["website.ProductPage"]
    template = "website/listing_page.html"


class ServiceIndexPage(IndexPage):
    subpage_types = ["website.ServicePage"]
    template = "website/listing_page.html"


# --------------------------------------------------------------------------- generic pages


class StandardPage(SeoPage):
    """About, privacy policy, terms and any other text page."""

    intro = models.TextField(blank=True)
    body = StreamField(BodyBlock(), blank=True, use_json_field=True)

    search_fields = Page.search_fields + [index.SearchField("intro"), index.SearchField("body")]
    content_panels = Page.content_panels + [FieldPanel("intro"), FieldPanel("body")]
    subpage_types = ["website.StandardPage"]

    @property
    def summary(self):
        return self.intro


class ContactPage(RoutablePageMixin, SeoPage):
    intro = models.TextField(blank=True)
    thank_you_title = models.CharField(max_length=120, default="Thank you, we've got your message")
    thank_you_text = models.TextField(
        default="We reply to every enquiry within one working day. A copy of your message is on its way to your inbox."
    )

    content_panels = Page.content_panels + [
        FieldPanel("intro"),
        MultiFieldPanel([FieldPanel("thank_you_title"), FieldPanel("thank_you_text")], "After sending"),
    ]
    parent_page_types = ["website.HomePage"]
    subpage_types = []
    max_count = 1

    @property
    def summary(self):
        return self.intro

    @path("")
    def contact(self, request):
        from .forms import EnquiryForm, handle_enquiry

        if request.method == "POST":
            form = EnquiryForm(request.POST)
            if handle_enquiry(request, form):
                return redirect(self.url + "thank-you/")
        else:
            form = EnquiryForm(initial={"interest": request.GET.get("interest", "")})
        return self.render(request, context_overrides={"form": form})

    @path("thank-you/")
    def thank_you(self, request):
        return self.render(
            request, template="website/contact_thank_you.html", context_overrides={"noindex_override": True}
        )


# --------------------------------------------------------------------------- blog


class BlogIndexPage(SeoPage):
    intro = models.TextField(blank=True)
    content_panels = Page.content_panels + [FieldPanel("intro")]
    parent_page_types = ["website.HomePage"]
    subpage_types = ["website.BlogPostPage"]
    max_count = 1

    @property
    def summary(self):
        return self.intro

    def get_context(self, request, *args, **kwargs):
        ctx = super().get_context(request, *args, **kwargs)
        posts = BlogPostPage.objects.child_of(self).live().public().order_by("-date")
        paginator = Paginator(posts, 9)
        try:
            ctx["posts"] = paginator.page(request.GET.get("page"))
        except (PageNotAnInteger, EmptyPage):
            ctx["posts"] = paginator.page(1)
        return ctx


class BlogPostPage(SeoPage):
    date = models.DateField(default=timezone.localdate)
    author = models.CharField(max_length=100, default="NepTech Systems")
    summary = models.TextField(help_text="Shown on the blog list and as the default meta description")
    cover = models.ForeignKey(
        "wagtailimages.Image", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    topic = models.CharField(max_length=40, blank=True, help_text="e.g. Petrochemicals, Dealers, Sustainability")
    body = StreamField(BodyBlock(), use_json_field=True)

    search_fields = Page.search_fields + [index.SearchField("summary"), index.SearchField("body")]
    content_panels = Page.content_panels + [
        MultiFieldPanel([FieldPanel("date"), FieldPanel("author"), FieldPanel("topic")], "Post details"),
        FieldPanel("summary"),
        FieldPanel("cover"),
        FieldPanel("body"),
    ]
    parent_page_types = ["website.BlogIndexPage"]
    subpage_types = []

    @property
    def reading_minutes(self):
        words = 0
        for block in self.body:
            words += len(str(block.render()).split())
        return max(1, round(words / 220))

    def get_context(self, request, *args, **kwargs):
        ctx = super().get_context(request, *args, **kwargs)
        ctx["related"] = (
            BlogPostPage.objects.live().public().sibling_of(self, inclusive=False).order_by("-date")[:3]
        )
        return ctx
