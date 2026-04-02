from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from accounts.models import CustomUser

from .models import Message


@login_required
def user_list_view(request):
    users = (
        CustomUser.objects.exclude(pk=request.user.pk)
        .annotate(
            unread_count=Count(
                "sent_messages",
                filter=Q(sent_messages__receiver=request.user, sent_messages__is_read=False),
            )
        )
        .order_by("username")
    )
    return render(request, "user_list.html", {"users": users})


@login_required
def chat_view(request, user_id):
    other_user = get_object_or_404(CustomUser, pk=user_id)
    chat_messages = Message.objects.filter(
        Q(sender=request.user, receiver=other_user)
        | Q(sender=other_user, receiver=request.user)
    ).select_related("sender", "receiver")

    Message.objects.filter(
        sender=other_user,
        receiver=request.user,
        is_read=False,
    ).update(is_read=True, read_at=timezone.now())

    return render(
        request,
        "chat.html",
        {
            "other_user": other_user,
            "chat_messages": chat_messages,
        },
    )
