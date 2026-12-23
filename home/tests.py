"""Comprehensive tests for DukaZetu navigation, HTMX behavior, auth, and multitenancy."""

from decimal import Decimal

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from config.menu import ADMINLTE_MENU
from inventory.models import ShopProduct, StockMovement
from organizations.models import Invitation, Membership, MembershipShop, Organization, Role
from organizations.services import accept_invitation, create_invitation, create_organization_with_owner
from payments.models import PaymentGateway
from products.models import Category, Product
from sales.models import Sale, SaleItem
from shops.models import Shop

User = get_user_model()


def _iter_menu_routes(items):
    for item in items:
        if "route" in item:
            yield item["text"], item["route"]
        if "submenu" in item:
            yield from _iter_menu_routes(item["submenu"])


class DukaZetuFoundationTests(TestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(email="alice@example.com", password="password123")
        EmailAddress.objects.create(user=self.user_a, email=self.user_a.email, verified=True, primary=True)
        self.org_a, self.membership_a = create_organization_with_owner(
            owner=self.user_a,
            name="Alpha Retail",
        )
        self.shop_a1 = Shop.objects.create(org=self.org_a, name="Alpha Main")
        self.shop_a2 = Shop.objects.create(org=self.org_a, name="Alpha Annex")
        self.cat_a = Category.objects.create(organization=self.org_a, name="Beverages")
        self.product_a = Product.objects.create(
            organization=self.org_a,
            category=self.cat_a,
            name="Sparkling Water",
            sku="SW-001",
        )
        self.sp_a = ShopProduct.objects.create(
            shop=self.shop_a1,
            product=self.product_a,
            selling_price=Decimal("100.00"),
            cost_price=Decimal("60.00"),
            is_available=True,
        )
        StockMovement.objects.create(
            shop_product=self.sp_a,
            movement_type=StockMovement.MovementType.PURCHASE,
            quantity=Decimal("20.000"),
            reference="INIT",
            created_by=self.user_a,
        )
        self.gateway_a = PaymentGateway.objects.create(
            organization=self.org_a,
            shop=self.shop_a1,
            provider=PaymentGateway.Provider.MPESA,
            display_name="Alpha M-Pesa",
            vault_secret_path="secret/data/super-secret-path-12345",
            is_active=True,
        )

        # Second tenant (must stay completely isolated)
        self.user_b = User.objects.create_user(email="bob@example.com", password="password123")
        self.org_b, _ = create_organization_with_owner(owner=self.user_b, name="Beta Mart")
        self.shop_b = Shop.objects.create(org=self.org_b, name="Beta Flagship")
        self.product_b = Product.objects.create(
            organization=self.org_b,
            name="Secret Beta Product",
            sku="BETA-999",
        )
        self.sale_b = Sale.objects.create(
            shop=self.shop_b,
            receipt_number="BETA-RCP-1",
            subtotal=Decimal("500.00"),
            tax_amount=Decimal("0.00"),
            total=Decimal("500.00"),
        )

    def _login_a(self):
        self.client.force_login(self.user_a)
        session = self.client.session
        session["current_organization_id"] = str(self.org_a.id)
        session["current_shop_id"] = str(self.shop_a1.id)
        session.save()

    # ------------------------------------------------------------------
    # 1. Navigation & Authentication
    # ------------------------------------------------------------------

    def test_all_sidebar_routes_resolve_and_require_auth(self):
        routes = list(_iter_menu_routes(ADMINLTE_MENU))
        self.assertGreater(len(routes), 20)

        # Anonymous users must be redirected to login for every sidebar page
        for label, route in routes:
            url = reverse(route)
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 302, f"Expected redirect for {label} ({route})")
            self.assertIn(reverse("account_login"), resp["Location"])

        # Authenticated users must get 200 for every sidebar page
        self._login_a()
        for label, route in routes:
            url = reverse(route)
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Expected 200 for {label} ({route})")
            self.assertContains(resp, 'id="main-content"')

    def test_allauth_login_and_signup_pages_render(self):
        for name in ("account_login", "account_signup", "account_reset_password"):
            resp = self.client.get(reverse(name))
            self.assertEqual(resp.status_code, 200, f"allauth {name} failed")

    # ------------------------------------------------------------------
    # 2. HTMX fragment vs full-page vs history restore
    # ------------------------------------------------------------------

    def test_htmx_navigation_returns_fragment_only(self):
        self._login_a()
        url = reverse("products:list")

        # Full page request
        full_resp = self.client.get(url)
        self.assertEqual(full_resp.status_code, 200)
        self.assertContains(full_resp, "app-sidebar")
        self.assertContains(full_resp, 'id="main-content"')
        self.assertIn("HX-Request", full_resp.get("Vary", ""))

        # HTMX navigation request
        htmx_resp = self.client.get(
            url,
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="main-content",
        )
        self.assertEqual(htmx_resp.status_code, 200)
        self.assertNotContains(htmx_resp, "app-sidebar")
        self.assertNotContains(htmx_resp, "app-footer")
        self.assertContains(htmx_resp, 'hx-swap-oob="true"')
        self.assertContains(htmx_resp, "Sparkling Water")

        # History restore must return full layout
        restore_resp = self.client.get(
            url,
            HTTP_HX_REQUEST="true",
            HTTP_HX_HISTORY_RESTORE_REQUEST="true",
        )
        self.assertEqual(restore_resp.status_code, 200)
        self.assertContains(restore_resp, "app-sidebar")

    def test_htmx_table_filter_and_search(self):
        self._login_a()
        Product.objects.create(organization=self.org_a, name="Cola Zero", sku="CZ-002")

        resp = self.client.get(
            reverse("products:list"),
            {"q": "Sparkling"},
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="table-container",
        )
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Sparkling Water")
        self.assertNotContains(resp, "Cola Zero")
        self.assertNotContains(resp, "app-sidebar")

    # ------------------------------------------------------------------
    # 3. Multitenancy & Security
    # ------------------------------------------------------------------

    def test_cross_tenant_isolation(self):
        self._login_a()

        # Shop list & detail
        self.assertNotContains(self.client.get(reverse("shops:shops_list")), "Beta Flagship")
        self.assertEqual(
            self.client.get(reverse("shops:shop_detail", kwargs={"shop_id": self.shop_b.id})).status_code,
            404,
        )

        # Product list & detail
        self.assertNotContains(self.client.get(reverse("products:list")), "Secret Beta Product")
        self.assertEqual(
            self.client.get(reverse("products:detail", kwargs={"pk": self.product_b.id})).status_code,
            404,
        )

        # Sales list & detail
        self.assertNotContains(self.client.get(reverse("sales:list")), "BETA-RCP-1")
        self.assertEqual(
            self.client.get(reverse("sales:detail", kwargs={"pk": self.sale_b.id})).status_code,
            404,
        )

        # Attempting to switch to another tenant's shop must fail
        self.client.post(reverse("shops:switch_shop"), {"shop": str(self.shop_b.id)})
        self.assertEqual(self.client.session["current_shop_id"], str(self.shop_a1.id))

    def test_restricted_member_shop_access(self):
        cashier = User.objects.create_user(email="cashier@example.com", password="password123")
        cashier_role = Role.objects.create(organization=self.org_a, name="Cashier")
        membership = Membership.objects.create(
            user=cashier,
            organization=self.org_a,
            role=cashier_role,
            status=Membership.Status.ACTIVE,
            has_all_shops_access=False,
        )
        MembershipShop.objects.create(membership=membership, shop=self.shop_a1)

        self.client.force_login(cashier)
        resp = self.client.get(reverse("shops:shops_list"))
        self.assertContains(resp, "Alpha Main")
        self.assertNotContains(resp, "Alpha Annex")
        self.assertEqual(
            self.client.get(reverse("shops:shop_detail", kwargs={"shop_id": self.shop_a2.id})).status_code,
            404,
        )

    def test_payment_gateway_never_exposes_vault_secret_path(self):
        self._login_a()
        resp = self.client.get(reverse("payments:gateways"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Alpha M-Pesa")
        self.assertNotContains(resp, "super-secret-path-12345")

    # ------------------------------------------------------------------
    # 4. Forms, CRUD, POS Checkout & Invitation Service
    # ------------------------------------------------------------------

    def test_shop_create_and_edit_workflow(self):
        self._login_a()
        resp = self.client.post(
            reverse("shops:create_shop"),
            {"name": "Alpha Westlands", "address": "Westlands Rd", "is_active": "on"},
        )
        self.assertEqual(resp.status_code, 302)
        new_shop = Shop.objects.get(org=self.org_a, name="Alpha Westlands")
        self.assertEqual(new_shop.address, "Westlands Rd")

        # Invalid form returns validation errors
        bad_resp = self.client.post(reverse("shops:create_shop"), {"name": ""})
        self.assertEqual(bad_resp.status_code, 200)
        self.assertContains(bad_resp, "This field is required.")

    def test_pos_cart_and_checkout_atomic(self):
        self._login_a()

        # Add item to cart
        add_resp = self.client.post(
            reverse("sales:pos_cart_add", kwargs={"shop_product_id": self.sp_a.id}),
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="pos-cart",
        )
        self.assertEqual(add_resp.status_code, 200)
        self.assertContains(add_resp, "Sparkling Water")
        self.assertContains(add_resp, "100.00")

        # Increment quantity
        self.client.post(
            reverse("sales:pos_cart_update", kwargs={"shop_product_id": self.sp_a.id}),
            {"action": "inc"},
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="pos-cart",
        )

        # Checkout
        checkout_resp = self.client.post(reverse("sales:pos_checkout"))
        self.assertEqual(checkout_resp.status_code, 302)
        sale = Sale.objects.get(shop=self.shop_a1)
        self.assertEqual(sale.total, Decimal("200.00"))
        self.assertEqual(SaleItem.objects.filter(sale=sale).count(), 1)
        mv = StockMovement.objects.get(shop_product=self.sp_a, movement_type=StockMovement.MovementType.SALE)
        self.assertEqual(mv.quantity, Decimal("-2.000"))

    def test_invitation_accept_uses_allauth_verification(self):
        invitee = User.objects.create_user(email="invitee@example.com", password="password123")
        role = Role.objects.create(organization=self.org_a, name="Staff")
        inv, _raw = create_invitation(
            organization=self.org_a,
            email="invitee@example.com",
            role=role,
            invited_by=self.membership_a,
        )

        # Unverified email rejected
        with self.assertRaisesMessage(ValueError, "Email verification required."):
            accept_invitation(invitation=inv, user=invitee)

        # Verified via allauth succeeds
        EmailAddress.objects.create(user=invitee, email=invitee.email, verified=True, primary=True)
        membership = accept_invitation(invitation=inv, user=invitee)
        self.assertEqual(membership.organization, self.org_a)
        inv.refresh_from_db()
        self.assertEqual(inv.status, Invitation.Status.ACCEPTED)
