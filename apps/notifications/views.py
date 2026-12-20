from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.utils.http import url_has_allowed_host_and_scheme

from .models import Notification


# ==========================================
# NOTIFICATION CENTRE
# ==========================================

@login_required
def notification_list(request):

    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by("-created_at")

    context = {
        "notifications": notifications,
        "total_count": notifications.count(),
        "unread_count": notifications.filter(
            is_read=False
        ).count(),
        "read_count": notifications.filter(
            is_read=True
        ).count(),
    }

    return render(
        request,
        "notifications/notification_list.html",
        context
    )


# ==========================================
# MARK NOTIFICATION AS READ
# ==========================================

@login_required
@require_POST
def mark_as_read(request, notification_id):

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=request.user
    )

    notification.is_read = True

    notification.save(
        update_fields=["is_read"]
    )

    if notification.link and url_has_allowed_host_and_scheme(
        notification.link,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure()
    ):
        return redirect(notification.link)

    return redirect("notifications:notification_list")


# ==========================================
# MARK ALL NOTIFICATIONS AS READ
# ==========================================

@login_required
@require_POST
def mark_all_as_read(request):

    Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).update(
        is_read=True
    )

    messages.success(
        request,
        "All notifications marked as read."
    )

    return redirect("notifications:notification_list")