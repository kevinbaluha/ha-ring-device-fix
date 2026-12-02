"""Ring Device Fix - patches ring_doorbell to recognize newer device models."""
from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

_LOGGER = logging.getLogger(__name__)

DOMAIN = "ring_device_fix"

# Devices to add to each constant list in ring_doorbell.const
# Format: { "CONST_NAME": ["kind1", "kind2", ...] }
PATCHES: dict[str, list[str]] = {
    "FLOODLIGHT_CAM_KINDS": ["osprey_floodlight"],
    "FLOODLIGHT_CAM_PRO_KINDS": ["cocoa_floodlight_v2"],
    "STICKUP_CAM_GEN3_KINDS": ["cocoa_camera_v2"],
    "INDOOR_CAM_GEN2_KINDS": ["stickup_cam_mini_v3"],
}


def _apply_patches() -> dict[str, list[str]]:
    """Monkey-patch ring_doorbell.const to add missing device kinds.

    Returns a dict of {const_name: [kinds_added]} for logging.
    """
    try:
        import ring_doorbell.const as ring_const  # noqa: PLC0415
    except ImportError:
        _LOGGER.error(
            "ring_doorbell is not installed. "
            "Make sure the official Ring integration is set up first."
        )
        return {}

    applied: dict[str, list[str]] = {}

    for const_name, new_kinds in PATCHES.items():
        existing: list[str] | None = getattr(ring_const, const_name, None)
        if existing is None:
            _LOGGER.warning(
                "ring_doorbell.const.%s not found — skipping (library version may differ)",
                const_name,
            )
            continue

        added: list[str] = []
        for kind in new_kinds:
            if kind not in existing:
                existing.append(kind)
                added.append(kind)

        if added:
            applied[const_name] = added
            _LOGGER.debug(
                "Patched ring_doorbell.const.%s: added %s (full list now: %s)",
                const_name,
                added,
                existing,
            )
        else:
            _LOGGER.debug(
                "ring_doorbell.const.%s already contains all target kinds — no patch needed",
                const_name,
            )

    return applied


async def async_setup(hass: HomeAssistant, config: dict[str, Any]) -> bool:
    """Apply patches at HA startup (YAML-based setup path)."""
    applied = await hass.async_add_executor_job(_apply_patches)
    if applied:
        _LOGGER.info(
            "Ring Device Fix applied patches: %s. "
            "Reload the Ring integration for changes to take effect.",
            applied,
        )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Apply patches when config entry is loaded (UI setup path)."""
    applied = await hass.async_add_executor_job(_apply_patches)
    if applied:
        _LOGGER.info(
            "Ring Device Fix applied patches: %s. "
            "Reload the Ring integration for changes to take effect.",
            applied,
        )
        hass.components.persistent_notification.async_create(
            "Ring Device Fix has patched the Ring library to recognize newer devices: "
            + ", ".join(
                f"{const}: {kinds}" for const, kinds in applied.items()
            )
            + ". Please reload the Ring integration (Settings → Devices & Services → Ring → ⋮ → Reload).",
            title="Ring Device Fix Active",
            notification_id="ring_device_fix_applied",
        )
    else:
        _LOGGER.info(
            "Ring Device Fix: no patches were needed (all device kinds already present)."
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload config entry. Patches are not reversed (would require HA restart)."""
    _LOGGER.info(
        "Ring Device Fix unloaded. Patches remain active until Home Assistant restarts."
    )
    return True
