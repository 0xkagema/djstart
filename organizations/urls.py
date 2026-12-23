from django.urls import path

from . import views

app_name = "organizations"

urlpatterns = [
    path("create/", views.create_organization, name="create"),
    path("switch/", views.switch_organization, name="switch"),
    path("settings/", views.settings_view, name="settings"),
    path("tax-settings/", views.tax_settings_view, name="tax_settings"),
    path("members/", views.members_view, name="members"),
    path("invitations/", views.invitations_view, name="invitations"),
    path("invitations/<uuid:invitation_id>/revoke/", views.revoke_invitation_view, name="revoke_invitation"),
    path("roles/", views.roles_view, name="roles"),
]
