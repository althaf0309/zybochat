from django.utils import timezone


class ActiveUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if request.user.is_authenticated:
            request.user.__class__.objects.filter(pk=request.user.pk).update(
                is_online=True,
                last_seen=timezone.now(),
            )
        return response
