from .models import Invitation, Membership

from django.db import transaction
from django.utils import timezone


@transaction.atomic
def accept_invitation(*, invitation, user):

    invitation = Invitation.objects.select_for_update().get(pk=invitation.pk)

    if invitation.status != Invitation.Status.PENDING:
        raise ValueError("Invitation is no longer valid.")

    if invitation.expires_at <= timezone.now():
        invitation.status = Invitation.Status.EXPIRED
        invitation.save(update_fields=["status"])
        raise ValueError("Invitation has expired.")

    if not user.is_email_verified:
        raise ValueError("Email verification required.")

    if user.email.casefold() != invitation.email.casefold():
        raise ValueError("Email does not match invitation.")

    membership, created = Membership.objects.get_or_create(
        user=user,
        organization=invitation.organization,
        defaults={
            "role": invitation.role,
            "status": Membership.Status.ACTIVE,
        },
    )

    if not created:
        raise ValueError("Already a member of this organization.")

    # Assign invited shop access here

    invitation.status = Invitation.Status.ACCEPTED
    invitation.accepted_by = user
    invitation.accepted_at = timezone.now()

    invitation.save(update_fields=["status", "accepted_by", "accepted_at"])

    return membership
