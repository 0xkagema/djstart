from django.http import HttpRequest

_circle = "bi bi-circle"
_list = "bi bi-justify-right"
_add = "bi bi-plus-circle"


def _is_staff(request: HttpRequest) -> bool:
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
    # PROJECTS
    # --------------------------------------------------
    {
        "header": "PROJECTS",
    },
  
    {
        "text": "Projects",
        "icon": "bi bi-receipt",
        "submenu": [
            {
                "text": "All Projects",
                "route": "home:index",
                "icon": _list,
            },
            
        ],
    },
    
]

# Dynamic user menu is rendered directly from request.user in
# templates/adminlte/partials/usermenu.html (no import-time DB access).
USERMENU = None
