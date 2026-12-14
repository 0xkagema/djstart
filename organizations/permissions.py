from .models import Membership


def has_permission(user, organization, permission_codename):
    if not user.is_authenticated:
        return False

    membership = (
        Membership.objects.filter(
            user=user,
            organization=organization,
            status=Membership.Status.ACTIVE,
        )
        .select_related("role")
        .first()
    )

    if not membership:
        return False

    return membership.role.permissions.filter(codename=permission_codename).exists()
