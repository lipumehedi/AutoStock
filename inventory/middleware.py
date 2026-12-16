"""Login brute-force protection.

After 10 failed login attempts from the same IP address for the same
username within 15 minutes, further attempts are blocked for the rest
of that window. A successful login clears the counter.

This uses Django's cache. On Render (single instance) the default
in-memory cache is enough; counters reset when the service restarts.
"""

from django.core.cache import cache
from django.http import HttpResponse

LOGIN_PATHS = {'/login/', '/admin/login/'}
MAX_FAILED_ATTEMPTS = 10
WINDOW_SECONDS = 15 * 60


def _client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', 'unknown')


class LoginRateLimitMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        is_login_post = (
            request.method == 'POST' and request.path in LOGIN_PATHS
        )
        cache_key = None
        if is_login_post:
            username = request.POST.get('username', '').strip().lower()
            cache_key = f'login-fail-{_client_ip(request)}-{username}'
            if cache.get(cache_key, 0) >= MAX_FAILED_ATTEMPTS:
                return HttpResponse(
                    '<h2>Too many failed login attempts</h2>'
                    '<p>Please wait 15 minutes and try again.</p>',
                    status=429,
                )

        response = self.get_response(request)

        if is_login_post:
            if response.status_code == 302:
                # Successful login: clear the failure counter.
                cache.delete(cache_key)
            elif response.status_code == 200:
                # Login form shown again = failed attempt.
                count = cache.get(cache_key, 0) + 1
                cache.set(cache_key, count, timeout=WINDOW_SECONDS)
        return response
