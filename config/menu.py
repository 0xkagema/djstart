"""1:1 sidebar menu + topbar dropdown data, mirroring the AdminLTE 4 HTML demo
(`src/html/components/dashboard/_sidenav-demo.astro` and `_topbar.astro`).

Every internal item uses `route:` (a named URL reversed by HrefFilter) rather
than a hardcoded path — the Django-idiomatic way; active-state detection still
works automatically (ActiveFilter derives patterns from the resolved href)."""

from crum import get_current_user

_circle = "bi bi-circle"
_list = "bi bi-justify-right"


def get_current_user_names():
    """Get the current user's first and last name."""
    user = get_current_user()
    if user:
        return f"{user.first_name} {user.last_name}"
    return "Guest"


def _is_staff(request) -> bool:
    """`can` callables receive the current request (GateFilter)."""
    return request.user.is_staff


ADMINLTE_MENU = [
    # --------------------------------------------------
    # OVERVIEW
    # --------------------------------------------------
    {
        "text": "Dashboard",
        "route": "home:dashboard",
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
        #"route": "sales:pos",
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
                # "route": "customers:list",
                "icon": _list,
            },
            {
                "text": "Customer Groups",
                # "route": "customers:groups",
                "icon": _circle,
            },
            {
                "text": "Credit Accounts",
                # "route": "customers:credit_accounts",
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
                # "route": "products:list",
                "icon": _list,
            },
            {
                "text": "Categories",
                # "route": "products:categories",
                "icon": _circle,
            },
            {
                "text": "Units of Measurement",
                # "route": "products:units",
                "icon": _circle,
            },
            {
                "text": "Stock Overview",
                # "route": "inventory:overview",
                "icon": _circle,
            },
            {
                "text": "Stock Movements",
                #"route": "inventory:movements",
                "icon": _circle,
            },
            {
                "text": "Stock Adjustments",
                #"route": "inventory:adjustments",
                "icon": _circle,
            },
            {
                "text": "Stock Transfers",
                #"route": "inventory:transfers",
                "icon": _circle,
            },
            {
                "text": "Low Stock",
                #"route": "inventory:low_stock",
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
                #"route": "purchases:list",
                "icon": _list,
            },
            {
                "text": "Purchase Orders",
                #"route": "purchases:orders",
                "icon": _circle,
            },
            {
                "text": "Goods Received",
                #"route": "purchases:goods_received",
                "icon": _circle,
            },
            {
                "text": "Suppliers",
               # "route": "purchases:suppliers",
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
                #"route": "payments:transactions",
                "icon": _circle,
            },
            {
                "text": "Payment Methods",
                #"route": "payments:methods",
                "icon": _circle,
            },
            {
                "text": "Reconciliation",
                #"route": "payments:reconciliation",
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
               # "route": "expenses:list",
                "icon": _circle,
            },
            {
                "text": "Expense Categories",
               # "route": "expenses:categories",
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
               # "route": "reports:sales",
                "icon": _circle,
            },
            {
                "text": "Inventory Reports",

               # "route": "reports:inventory",
                "icon": _circle,
            },
            {
                "text": "Purchase Reports",
                # "route": "reports:purchases",
                "icon": _circle,
            },
            {
                "text": "Financial Reports",
                # "route": "reports:financial",
                "icon": _circle,
            },
            {
                "text": "Tax Reports",
                # "route": "reports:tax",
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
                # "route": "shops:list",
                "icon": _circle,
            },
            {
                "text": "Add Shop",
                # "route": "shops:create",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Team & Access",
        "icon": "bi bi-people-fill",
        "submenu": [
            {
                "text": "Team Members",
                # "route": "organizations:members",
                "icon": _circle,
            },
            {
                "text": "Invitations",
                # "route": "organizations:invitations",
                "icon": _circle,
            },
            {
                "text": "Roles & Permissions",
                # "route": "organizations:roles",
                "icon": _circle,
            },
        ],
    },
    {
        "text": "Notifications",
        # "route": "notifications:list",
        "icon": "bi bi-bell",
    },
    {
        "text": "Audit Logs",
        # "route": "audit_logs:list",
        "icon": "bi bi-journal-text",
    },
    {
        "text": "Settings",
        "icon": "bi bi-gear",
        "submenu": [
            {
                "text": "Organization Profile",
                # "route": "organizations:settings",
                "icon": _circle,
            },
            {
                "text": "Receipt & Invoice",
                # "route": "shops:document_settings",
                "icon": _circle,
            },
            {
                "text": "Payment Gateways",
                # "route": "payments:gateways",
                "icon": _circle,
            },
            {
                "text": "Tax Configuration",
                # "route": "organizations:tax_settings",
                "icon": _circle,
            },
        ],
    },
]


# --- Topbar dropdown data (mirrors _topbar.astro) ---
NAVBAR_MESSAGES = {
    "count": 3,
    "items": [
        {
            "image": "adminlte/img/user1-128x128.jpg",
            "name": "Brad Diesel",
            "text": "Call me whenever you can...",
            "time": "4 Hours Ago",
            "star": "danger",
        },
        {
            "image": "adminlte/img/user2-160x160.jpg",
            "name": "John Pierce",
            "text": "I got your message bro",
            "time": "4 Hours Ago",
            "star": "secondary",
        },
        {
            "image": "adminlte/img/user3-128x128.jpg",
            "name": "Nora Silvester",
            "text": "The subject goes here",
            "time": "4 Hours Ago",
            "star": "warning",
        },
    ],
}

NAVBAR_NOTIFICATIONS = {
    "count": 15,
    "items": [
        {"icon": "bi bi-envelope", "text": "4 new messages", "time": "3 mins"},
        {"icon": "bi bi-people-fill", "text": "8 friend requests", "time": "12 hours"},
        {"icon": "bi bi-file-earmark-fill", "text": "3 new reports", "time": "2 days"},
    ],
}

USERMENU = {
    "image": "adminlte/img/user2-160x160.jpg",
    "name": get_current_user_names(),
    # "description": "Web Developer",
    # "since": "Member since Nov. 2023",
    # "stats": [
    #     {"label": "Followers", "url": "#"},
    #     {"label": "Sales", "url": "#"},
    #     {"label": "Friends", "url": "#"},
    # ],
}
