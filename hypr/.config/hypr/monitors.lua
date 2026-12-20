-- Scale, resolution and arrangement are set from the monitor panel in the top
-- bar, as are refresh rate and rotation, and saved for each monitor in
-- ~/.local/state/omarchy/monitors/settings. This file is for what the panel
-- doesn't cover, and it loads after Omarchy's defaults. A choice made in the
-- panel still wins for that monitor.
--
-- See https://wiki.hypr.land/Configuring/Basics/Monitors/
-- List current monitors and supported resolutions with: hyprctl monitors all

local omarchy_monitor_scale = 1.5

-- Internal BOE panel. The connector is eDP-2, not eDP-1 -- confirmed against
-- `hyprctl monitors`, which also lists 1920x1080@144 among its modes. Without
-- this rule the panel only picks up a scale by accident, through the ""
-- fallback below, and runs at the preferred mode instead of 144Hz.
hl.monitor({ output = "eDP-2", mode = "1920x1080@144", position = "0x0", scale = 1.5, vrr = 1 })

-- Fallback for any other/external monitor.
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = omarchy_monitor_scale })
