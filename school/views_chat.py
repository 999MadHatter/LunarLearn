from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from .models import Profile, ChatMessage


BLOCKED = [
    # minimal safety blocklist — expand later
    "http://", "https://",  # discourage random links for minors for now
]


@login_required
def chatroom(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "hide" and profile.role in ("teacher", "admin"):
            mid = request.POST.get("message_id")
            ChatMessage.objects.filter(id=mid).update(is_hidden=True)
            messages.info(request, "Message hidden.")
            return redirect("chatroom")

        body = (request.POST.get("body") or "").strip()
        if not body:
            messages.error(request, "Message cannot be empty.")
        elif len(body) > 1000:
            messages.error(request, "Message too long.")
        elif any(b in body.lower() for b in BLOCKED):
            messages.error(request, "Links are not allowed in chat right now.")
        else:
            # rate limit: max 20 messages / 10 minutes
            recent = ChatMessage.objects.filter(
                author=request.user,
                created_at__gte=timezone.now() - timedelta(minutes=10),
            ).count()
            if recent >= 20:
                messages.error(request, "Slow down — try again in a few minutes.")
            else:
                ChatMessage.objects.create(author=request.user, body=body)
        return redirect("chatroom")

    qs = ChatMessage.objects.filter(is_hidden=False).select_related("author")[:80]
    chat_messages = list(reversed(list(qs)))
    return render(request, "school/chatroom.html", {
        "chat_messages": chat_messages,
        "nav": "chat",
        "is_staff_mod": profile.role in ("teacher", "admin"),
    })
