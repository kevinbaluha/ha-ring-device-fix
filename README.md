# Ring Device Fix for Home Assistant

A HACS-installable custom integration that fixes Ring devices showing as **"Unknown Stickup Cam"** in Home Assistant.

## The Problem

The `python-ring-doorbell` library (used by HA's built-in Ring integration) doesn't recognize newer Ring device model identifiers. If you have one of these devices, it may show up with no light, siren, or motion entities:

| Device | Internal Kind | Status |
|--------|--------------|--------|
| Ring Floodlight Cam 2K (newest) | `osprey_floodlight` | Fixed by this integration |
| Ring Floodlight Cam Pro 2nd Gen | `cocoa_floodlight_v2` | Fixed by this integration |
| Ring Outdoor Cam Plus | `cocoa_camera_v2` | Fixed by this integration |
| Ring Indoor Cam Plus | `stickup_cam_mini_v3` | Fixed by this integration |

The upstream fix is tracked in [python-ring-doorbell#567](https://github.com/python-ring-doorbell/python-ring-doorbell/pull/567) but hasn't been merged yet. This integration monkey-patches the library at runtime until the official fix lands.

## Installation via HACS

### Method 1: Custom Repository (recommended)

1. Open HACS in Home Assistant
2. Go to **Integrations**
3. Click the three-dot menu (⋮) → **Custom repositories**
4. Add `https://github.com/kevinbaluha/ha-ring-device-fix` as an **Integration**
5. Search for **Ring Device Fix** and install it
6. Restart Home Assistant

### Method 2: Manual Installation

1. Download the latest release from [GitHub](https://github.com/kevinbaluha/ha-ring-device-fix/releases)
2. Copy the `custom_components/ring_device_fix` folder into your HA `custom_components` directory
3. Restart Home Assistant

## Setup

After installation and restart:

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Ring Device Fix** and click it
3. Click **Submit** (no configuration needed)
4. Go back to **Settings → Devices & Services**, find **Ring**, click the three-dot menu (⋮) → **Reload**

Your Ring devices should now appear with all their entities (lights, sirens, motion sensors).

## How It Works

This integration patches `ring_doorbell.const` at startup to add missing device identifiers to the appropriate constant lists:

```python
FLOODLIGHT_CAM_KINDS     += ["osprey_floodlight"]
FLOODLIGHT_CAM_PRO_KINDS += ["cocoa_floodlight_v2"]
STICKUP_CAM_GEN3_KINDS   += ["cocoa_camera_v2"]
INDOOR_CAM_GEN2_KINDS    += ["stickup_cam_mini_v3"]
```

The patch is applied before the Ring integration loads its devices, so all device-specific entities are created correctly.

## When This Integration Is No Longer Needed

Once the upstream `python-ring-doorbell` library includes these device kinds natively (and HA ships the updated version), this integration becomes a no-op — it checks before adding a kind, so there's no harm in leaving it installed. You can safely remove it once your Ring devices show correctly without it.

## Troubleshooting

- **Devices still show as Unknown after setup:** Make sure you reloaded the Ring integration after setting up Ring Device Fix. If that doesn't work, try a full HA restart.
- **No entities visible:** Check **Settings → System → Logs** and filter for `ring_device_fix` to see what was patched.
- **ring_doorbell not found error:** Ensure the official Ring integration is installed and you've set it up at least once.

## Contributing

If you have another Ring device that isn't recognized, please open an issue with the device model name and its internal `kind` identifier (visible in HA logs when the device is "unknown").

## License

MIT
