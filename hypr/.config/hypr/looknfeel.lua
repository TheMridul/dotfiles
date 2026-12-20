-- Animation tuning for the 144Hz internal panel (see monitors.lua for VRR).
-- Omarchy's stock speeds (windows 3.79, windowsIn 4.1, border 5.39, fade
-- 3.03 — see /usr/share/omarchy/default/hypr/looknfeel.lua) were tuned
-- generically and read as slightly loose/laggy at 144Hz. These overrides
-- keep the same non-overshooting curves (easeOutQuint / almostLinear) but
-- cut each duration by roughly a third for a snappier, tighter feel, and
-- speed up the open/close pop so it doesn't lag behind fast window spawns.
-- https://wiki.hypr.land/Configuring/Advanced-and-Cool/Animations/
hl.animation({ leaf = "windows", enabled = true, speed = 2.6, bezier = "easeOutQuint" })
hl.animation({ leaf = "windowsIn", enabled = true, speed = 2.8, bezier = "easeOutQuint", style = "popin 90%" })
hl.animation({ leaf = "windowsOut", enabled = true, speed = 1.1, bezier = "linear", style = "popin 90%" })
hl.animation({ leaf = "border", enabled = true, speed = 3.6, bezier = "easeOutQuint" })
hl.animation({ leaf = "fadeIn", enabled = true, speed = 1.2, bezier = "almostLinear" })
hl.animation({ leaf = "fadeOut", enabled = true, speed = 1.0, bezier = "almostLinear" })
hl.animation({ leaf = "fade", enabled = true, speed = 2.1, bezier = "quick" })

-- Frosted-glass blur behind translucent windows (foot uses alpha=0.8 + blur=yes).
hl.config({
  decoration = {
    blur = {
      enabled = true,
      size = 12,
      passes = 4,
      vibrancy = 0.18,
      noise = 0.02,
      brightness = 1.0,
      contrast = 1.0,
    },
  },
})

-- Keep the cursor where it is on a workspace switch. Omarchy warps it to the
-- focused window's centre (warp_on_change_workspace = 1), which jumps the
-- pointer when cycling workspaces with the mouse side buttons.
hl.config({ cursor = { warp_on_change_workspace = 0 } })
