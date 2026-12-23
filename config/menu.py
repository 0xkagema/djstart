"""Sidebar navigation configuration for DukaZetu POS.

Every internal item uses `route:` (a named URL reversed by HrefFilter).
Active-state detection runs per request via ActiveFilter and is also synced
client-side after HTMX navigation/history restore.
"""

_circle = "bi bi-circle"
_list = "bi bi-justify-right"
_add = "bi bi-plus-circle"


def _is_staff(request) -> bool:
    """Example permission callable for future GateFilter enforcement."""
    return request.user.is_staff


ADMINLTE_MENU = [
    # --------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------
    {
        "text": "Dashboard",
        "route": "home:index",
        "icon": "bi bi-speedometer2",
    },

    # --------------------------------------------------
    # SALES & COMMERCE
    # --------------------------------------------------
    {
        "header": "SALES & COMMERCE",
    },
    {
        "text": "Point of Sale",
        "route": "sales:point_of_sale",
        "icon": "bi bi-cart",
    },
    {
        "text": "Sales",
        "icon": "bi bi-receipt",
        "submenu": [
            {
                "text": "All Sales",
                "route": "sales:list",
                "icon": _list,
            },
            {
                "text": "Quotations",
                "route": "sales:quotations",
                "icon": _circle,
            },
            {
                "text": "Invoices",
                "route": "sales:invoices",
                "icon": _circle,
            },
            {
                "text": "Returns & Refunds",
                "route": "sales:returns_and_refunds",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Customers",
        "icon": "bi bi-people",
        "submenu": [
            {
                "text": "All Customers",
                "route": "customers:list",
                "icon": _list,
            },
            {
                "text": "Customer Groups",
                "route": "customers:groups",
                "icon": _circle,
            },
            {
                "text": "Credit Accounts",
                "route": "customers:credit_accounts",
                "icon": _circle,
            },
        ],
    },

    # --------------------------------------------------
    # INVENTORY & PROCUREMENT
    # --------------------------------------------------
    {
        "header": "INVENTORY & PROCUREMENT",
    },
    {
        "text": "Products & Inventory",
        "icon": "bi bi-boxes",
        "submenu": [
            {
                "text": "All Products",
                "route": "products:list",
                "icon": _list,
            },
            {
                "text": "Categories",
                "route": "products:categories",
                "icon": _circle,
            },
            {
                "text": "Units of Measurement",
                "route": "products:units",
                "icon": _circle,
            },
            {
                "text": "Stock Overview",
                "route": "inventory:overview",
                "icon": _circle,
            },
            {
                "text": "Stock Movements",
                "route": "inventory:movements",
                "icon": _circle,
            },
            {
                "text": "Stock Adjustments",
                "route": "inventory:adjustments",
                "icon": _circle,
            },
            {
                "text": "Stock Transfers",
                "route": "inventory:transfers",
                "icon": _circle,
            },
            {
                "text": "Low Stock",
                "route": "inventory:low_stock",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Purchases",
        "icon": "bi bi-cart-plus",
        "submenu": [
            {
                "text": "All Purchases",
                "route": "purchases:list",
                "icon": _list,
            },
            {
                "text": "Purchase Orders",
                "route": "purchases:orders",
                "icon": _circle,
            },
            {
                "text": "Goods Received",
                "route": "purchases:goods_received",
                "icon": _circle,
            },
            {
                "text": "Suppliers",
                "route": "purchases:suppliers",
                "icon": _circle,
            },
        ],
    },

    # --------------------------------------------------
    # FINANCE
    # --------------------------------------------------
    {
        "header": "FINANCE",
    },
    {
        "text": "Payments",
        "icon": "bi bi-credit-card",
        "submenu": [
            {
                "text": "Transactions",
                "route": "payments:transactions",
                "icon": _circle,
            },
            {
                "text": "Payment Methods",
                "route": "payments:methods",
                "icon": _circle,
            },
            {
                "text": "Reconciliation",
                "route": "payments:reconciliation",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Expenses",
        "icon": "bi bi-wallet2",
        "submenu": [
            {
                "text": "All Expenses",
                "route": "expenses:list",
                "icon": _circle,
            },
            {
                "text": "Expense Categories",
                "route": "expenses:categories",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Reports & Analytics",
        "icon": "bi bi-graph-up-arrow",
        "submenu": [
            {
                "text": "Sales Reports",
                "route": "reports:sales",
                "icon": _circle,
            },
            {
                "text": "Inventory Reports",
                "route": "reports:inventory",
                "icon": _circle,
            },
            {
                "text": "Purchase Reports",
                "route": "reports:purchases",
                "icon": _circle,
            },
            {
                "text": "Financial Reports",
                "route": "reports:financial",
                "icon": _circle,
            },
            {
                "text": "Tax Reports",
                "route": "reports:tax",
                "icon": _circle,
            },
        ],
    },

    # --------------------------------------------------
    # ORGANIZATION MANAGEMENT
    # --------------------------------------------------
    {
        "header": "ORGANIZATION",
    },
    {
        "text": "Shops",
        "icon": "bi bi-shop",
        "submenu": [
            {
                "text": "All Shops",
                "route": "shops:shops_list",
                "icon": _circle,
            },
            {
                "text": "Add Shop",
                "route": "shops:create_shop",
                "icon": _add,
            },
        ],
    },
    {
        "text": "Team & Access",
        "icon": "bi bi-people-fill",
        "submenu": [
            {
                "text": "Team Members",
                "route": "organizations:members",
                "icon": "bi bi-people",
            },
            {
                "text": "Invitations",
                "route": "organizations:invitations",
                "icon": "bi bi-envelope",
            },
            {
                "text": "Roles & Permissions",
                "route": "organizations:roles",
                "icon": "bi bi-shield-lock",
            },
        ],
    },
    {
        "text": "Notifications",
        "route": "notifications:list",
        "icon": "bi bi-bell",
    },
    {
        "text": "Audit Logs",
        "route": "audit_logs:list",
        "icon": "bi bi-journal-text",
    },
    {
        "text": "Settings",
        "icon": "bi bi-gear",
        "submenu": [
            {
                "text": "Organization Profile",
                "route": "organizations:settings",
                "icon": _circle,
            },
            {
                "text": "Receipt & Invoice",
                "route": "shops:document_settings",
                "icon": _circle,
            },
            {
                "text": "Payment Gateways",
                "route": "payments:gateways",
                "icon": _circle,
            },
            {
                "text": "Tax Configuration",
                "route": "organizations:tax_settings",
                "icon": _circle,
            },
        ],
    },
]

# Dynamic user menu is rendered directly from request.user in
# templates/adminlte/partials/usermenu.html (no import-time DB access).
USERMENU = None
