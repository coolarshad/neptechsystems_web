import logging
import time

from django import forms
from django.conf import settings
from django.core import signing
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.template.loader import render_to_string

from .models import Enquiry, ProductPage, ServicePage, SiteSettings

logger = logging.getLogger("website")

MIN_SECONDS = 3  # bots submit instantly; people take longer than this
TOKEN_SALT = "website.enquiry"


def interest_choices():
    choices = [("", "Choose one")]
    for page in ProductPage.objects.live().order_by("path"):
        choices.append((page.slug, page.title))
    for page in ServicePage.objects.live().order_by("path"):
        choices.append((page.slug, page.title))
    choices.append(("other", "Something else"))
    return choices


class EnquiryForm(forms.ModelForm):
    interest = forms.ChoiceField(label="I'm interested in")
    # Honeypot: hidden from people with CSS, bots fill it in.
    website = forms.CharField(required=False, label="Leave this empty")
    ts = forms.CharField(widget=forms.HiddenInput)

    class Meta:
        model = Enquiry
        fields = ["name", "email", "phone", "company", "country", "interest", "message"]
        labels = {"name": "Your name", "email": "Work email", "company": "Company", "message": "How can we help?"}
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "A few lines about your business and what you need"}),
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}),
            "company": forms.TextInput(attrs={"autocomplete": "organization"}),
            "country": forms.TextInput(attrs={"autocomplete": "country-name"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["interest"].choices = interest_choices()
        if not self.is_bound:
            self.initial["ts"] = signing.dumps(time.time(), salt=TOKEN_SALT)
        self.fields["website"].widget.attrs.update({"tabindex": "-1", "autocomplete": "off"})

    def interest_label(self):
        return dict(self.fields["interest"].choices).get(self.cleaned_data.get("interest"), "")

    def clean_message(self):
        msg = self.cleaned_data["message"].strip()
        if len(msg) < 10:
            raise forms.ValidationError("Please write a little more so we can help.")
        if msg.lower().count("http") > 3:
            raise forms.ValidationError("Please include no more than three links.")
        return msg

    def clean(self):
        data = super().clean()
        if data.get("website"):
            raise forms.ValidationError("Your message could not be sent.", code="spam")
        try:
            started = signing.loads(data.get("ts", ""), salt=TOKEN_SALT, max_age=60 * 60 * 24)
        except signing.BadSignature:
            raise forms.ValidationError("The form expired. Please reload the page and try again.", code="expired")
        if time.time() - float(started) < MIN_SECONDS:
            raise forms.ValidationError("Your message could not be sent.", code="spam")
        return data


def _client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    return (forwarded.split(",")[0].strip() if forwarded else request.META.get("REMOTE_ADDR")) or None


def handle_enquiry(request, form):
    """Validate, rate-limit, store and email an enquiry. Returns True when it was accepted."""
    ip = _client_ip(request)
    key = f"enquiry-rate:{ip}"
    if cache.get(key, 0) >= settings.ENQUIRY_RATE_LIMIT:
        form.add_error(None, "You've sent several messages already. Please email us directly instead.")
        return False
    if not form.is_valid():
        return False
    cache.set(key, cache.get(key, 0) + 1, 60 * 60)

    enquiry = form.save(commit=False)
    enquiry.interest = form.interest_label() or form.cleaned_data["interest"]
    enquiry.ip_address = ip
    enquiry.source_url = request.META.get("HTTP_REFERER", "")[:500]
    enquiry.save()

    site_settings = SiteSettings.for_request(request)
    ctx = {"enquiry": enquiry, "settings": site_settings, "admin_url": settings.WAGTAILADMIN_BASE_URL}
    try:
        EmailMessage(
            subject=f"New enquiry: {enquiry.interest} – {enquiry.name}",
            body=render_to_string("website/email/enquiry_notification.txt", ctx),
            to=site_settings.recipients,
            reply_to=[enquiry.email],
        ).send()
        enquiry.emailed = True
        enquiry.save(update_fields=["emailed"])
    except Exception:  # the enquiry is saved; never lose it because SMTP failed
        logger.exception("Could not email enquiry %s", enquiry.pk)

    if site_settings.send_auto_reply:
        try:
            EmailMessage(
                subject=f"We received your message – {site_settings.company_name}",
                body=render_to_string("website/email/enquiry_auto_reply.txt", ctx),
                to=[enquiry.email],
                reply_to=[site_settings.contact_email],
            ).send()
        except Exception:
            logger.exception("Could not send auto-reply for enquiry %s", enquiry.pk)
    return True
