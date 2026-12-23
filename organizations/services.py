"""Application services for organizations, memberships, and invitations."""

from __future__ import annotations

import hashlib
import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from .models import Invitation, Membership, Organization, Role


def _user_has_verified_email(user) -> bool:
    """Check email verification via django-allauth's EmailAddress model."""
    if not user or not user.is_authenticated:
        return False
    if hasattr(user, "is_email_verified"):
        return bool(user.is_email_verified)
    from allauth.account.models import EmailAddress

    return EmailAddress.objects.filter(
        user=user,
        email__iexact=user.email,
        verified=True,
    ).exists()


def _generate_unique_slug(name: str) -> str:
    base = slugify(name) or "organization"
    slug = base
    counter = 1
    while Organization.objects.filter(slug=slug).exists():
        counter += 1
        slug = f"{base}-{counter}"
    return slug


@transaction.atomic
def create_organization_with_owner(
    *,
    owner,
    name: str,
    address: str = "",
    phone_number: str = "",
    email: str = "",
    website: str = "",
    logo=None,
) -> tuple[Organization, Membership]:
    """Create an organization, its default Owner role, and the owner membership."""
    org = Organization.objects.create(
        owner=owner,
        name=name.strip(),
        slug=_generate_unique_slug(name),
        address=address.strip(),
        phone_number=phone_number.strip(),
        email=email.strip(),
        website=website.strip(),
        logo=logo,
        is_active=True,
    )
    owner_role = Role.objects.create(
        organization=org,
        name="Owner",
        description="Full administrative access to the organization and all shops.",
        is_system=True,
        is_owner=True,
    )
    membership = Membership.objects.create(
        user=owner,
        organization=org,
        role=owner_role,
        status=Membership.Status.ACTIVE,
        has_all_shops_access=True,
    )
    return org, membership


def hash_invitation_token(raw_token: str) -> str:
    """Store only SHA-256 hashes of invitation tokens."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


@transaction.atomic
def create_invitation(
    *,
    organization: Organization,
    email: str,
    role: Role,
    invited_by: Membership,
    expires_in_days: int = 7,
) -> tuple[Invitation, str]:
    """Create a pending invitation and return (invitation, raw_token)."""
    if role.organization_id != organization.id:
        raise ValueError("Selected role does not belong to this organization.")
    if invited_by.organization_id != organization.id:
        raise ValueError("Inviter does not belong to this organization.")

    raw_token = secrets.token_urlsafe(32)
    invitation = Invitation.objects.create(
        organization=organization,
        email=email.strip().lower(),
        role=role,
        invited_by=invited_by,
        token_hash=hash_invitation_token(raw_token),
        status=Invitation.Status.PENDING,
        expires_at=timezone.now() + timedelta(days=expires_in_days),
    )
    return invitation, raw_token


@transaction.atomic
def revoke_invitation(*, invitation: Invitation, organization: Organization) -> Invitation:
    """Revoke a pending invitation belonging to the given organization."""
    inv = Invitation.objects.select_for_update().get(
        pk=invitation.pk,
        organization=organization,
    )
    if inv.status != Invitation.Status.PENDING:
        raise ValueError("Only pending invitations can be revoked.")
    inv.status = Invitation.Status.REVOKED
    inv.save(update_fields=["status", "updated_at"])
    return inv


@transaction.atomic
def accept_invitation(*, invitation, user):
    """Accept a pending invitation after verifying expiry, email verification, and match."""
    invitation = Invitation.objects.select_for_update().get(pk=invitation.pk)

    if invitation.status != Invitation.Status.PENDING:
        raise ValueError("Invitation is no longer valid.")

    if invitation.expires_at <= timezone.now():
        invitation.status = Invitation.Status.EXPIRED
        invitation.save(update_fields=["status"])
        raise ValueError("Invitation has expired.")

    if not _user_has_verified_email(user):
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

    invitation.status = Invitation.Status.ACCEPTED
    invitation.accepted_by = user
    invitation.accepted_at = timezone.now()

    invitation.save(update_fields=["status", "accepted_by", "accepted_at"])

    return membership
