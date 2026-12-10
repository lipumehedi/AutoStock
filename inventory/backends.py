from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend


class EmailOrUsernameBackend(ModelBackend):
    """Log in with username OR email address."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None:
            return None
        User = get_user_model()
        user = None
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            matches = list(User.objects.filter(email__iexact=username)[:2])
            if len(matches) == 1:
                user = matches[0]
        if user is not None and user.check_password(password) \
                and self.user_can_authenticate(user):
            return user
        return None
