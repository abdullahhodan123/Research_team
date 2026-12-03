"""Context processor: puts the site settings on EVERY template."""
from .models import SiteSettings

# Multi-segment list pages whose banner key is the LAST path segment.
_TAIL_KEYS = {"publications", "team"}


def site_settings(request):
    settings = SiteSettings.get_settings()
    # Inner-page banner for the current path (None on home & detail pages).
    parts = [p for p in request.path_info.split("/") if p]
    key = None
    if len(parts) == 1 and parts[0] in SiteSettings.DEFAULT_PAGE_HEROS:
        key = parts[0]
    elif len(parts) == 2 and parts[0] == "research" and parts[1] in _TAIL_KEYS:
        key = parts[1]
    page_hero = settings.page_hero_for(key) if key else None
    return {"site_settings": settings, "page_hero": page_hero}
