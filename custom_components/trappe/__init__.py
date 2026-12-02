"""Trappeopmåling: gemmer trapper fra appen i Home Assistant og viser appen i sidemenuen."""

from __future__ import annotations

import json
import logging
import os
import re
import threading
from pathlib import Path

from aiohttp import web

from homeassistant.components import frontend
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import APP_URL, DOMAIN, MAX_BYTES, PANEL_URL_PATH, STORAGE_DIR

_LOGGER = logging.getLogger(__name__)
_ID_RE = re.compile(r"^[A-Za-z0-9_-]{4,64}$")
WWW = Path(__file__).parent / "www"


class Store:
    """Filbaseret lager i /config/trappe/trapper (én JSON-fil pr. trappe)."""

    def __init__(self, root: str) -> None:
        self.dir = Path(root) / "trapper"
        self._laas = threading.RLock()

    def ensure(self) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)

    def _read(self, f: Path) -> dict | None:
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            return d if isinstance(d, dict) else None
        except (OSError, ValueError):
            _LOGGER.warning("Kunne ikke læse %s", f)
            return None

    def liste(self, user) -> list[dict]:
        ud = []
        for f in self.dir.glob("*.json"):
            d = self._read(f)
            if d and adgang(user, d):
                ud.append(d)
        return ud

    def put(self, tid: str, obj: dict, user) -> int:
        with self._laas:
            f = self.dir / f"{tid}.json"
            cur = self._read(f) if f.exists() else None
            if cur is not None:
                if not adgang(user, cur):
                    return 403
                obj["ejer"] = cur.get("ejer")
            else:
                obj["ejer"] = user.id
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp, f)
            return 200

    def slet(self, tid: str, user) -> int:
        with self._laas:
            f = self.dir / f"{tid}.json"
            if not f.exists():
                return 200
            cur = self._read(f)
            if cur is not None and not adgang(user, cur):
                return 403
            f.unlink()
            return 200


def adgang(user, d: dict) -> bool:
    """Administratorer ser alle trapper; andre kun deres egne."""
    if user is None:
        return False
    return bool(user.is_admin) or d.get("ejer") == user.id


class _Base(HomeAssistantView):
    requires_auth = True

    def __init__(self, hass: HomeAssistant, store: Store) -> None:
        self.hass = hass
        self.store = store


class TrapperView(_Base):
    url = "/api/trappe/trapper"
    name = "api:trappe:trapper"

    async def get(self, request: web.Request) -> web.Response:
        return self.json(await self.hass.async_add_executor_job(self.store.liste, request["hass_user"]))


class TrappeView(_Base):
    url = "/api/trappe/trapper/{tid}"
    name = "api:trappe:trappe"

    async def put(self, request: web.Request, tid: str) -> web.Response:
        if not _ID_RE.match(tid):
            return self.json_message("Ugyldigt id", 400)
        body = await request.read()
        if len(body) > MAX_BYTES:
            return self.json_message("For stor", 413)
        try:
            obj = json.loads(body)
        except ValueError:
            return self.json_message("Ugyldig JSON", 400)
        if not isinstance(obj, dict) or obj.get("id") != tid or not isinstance(obj.get("inputs"), dict):
            return self.json_message("Forkert indhold", 400)
        status = await self.hass.async_add_executor_job(self.store.put, tid, obj, request["hass_user"])
        if status == 403:
            return self.json_message("Ingen adgang", 403)
        return self.json({"ok": True})

    async def delete(self, request: web.Request, tid: str) -> web.Response:
        if not _ID_RE.match(tid):
            return self.json_message("Ugyldigt id", 400)
        status = await self.hass.async_add_executor_job(self.store.slet, tid, request["hass_user"])
        if status == 403:
            return self.json_message("Ingen adgang", 403)
        return self.json({"ok": True})


class AppRedirectView(HomeAssistantView):
    """Kort adresse: /trappe-start → appen."""

    url = "/trappe-start"
    name = "trappe:start"
    requires_auth = False

    async def get(self, request: web.Request) -> web.Response:
        raise web.HTTPFound(f"{APP_URL}/index.html")


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Sæt integrationen op."""
    store = Store(hass.config.path(STORAGE_DIR))
    await hass.async_add_executor_job(store.ensure)

    data = hass.data.setdefault(DOMAIN, {})
    if not data.get("http_registered"):
        # HTTP-ruter kan ikke fjernes igen, så de registreres kun én gang pr. opstart.
        await hass.http.async_register_static_paths([StaticPathConfig(APP_URL, str(WWW), False)])
        for view in (TrapperView(hass, store), TrappeView(hass, store), AppRedirectView()):
            hass.http.register_view(view)
        data["http_registered"] = True

    frontend.async_register_built_in_panel(
        hass,
        component_name="iframe",
        sidebar_title="Trapper",
        sidebar_icon="mdi:stairs",
        frontend_url_path=PANEL_URL_PATH,
        config={"url": f"{APP_URL}/index.html"},
        require_admin=False,
        update=True,
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Fjern sidepanelet."""
    frontend.async_remove_panel(hass, PANEL_URL_PATH)
    return True
