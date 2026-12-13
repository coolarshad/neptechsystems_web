from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    """301 www.neptechsystems.com (and any other alias) to the one canonical host.

    Active only when settings.CANONICAL_HOST is set (production).
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.host = getattr(settings, "CANONICAL_HOST", "")

    def __call__(self, request):
        if self.host:
            host = request.get_host().split(":")[0].lower()
            if host == "www." + self.host:
                return HttpResponsePermanentRedirect(f"https://{self.host}{request.get_full_path()}")
        return self.get_response(request)
