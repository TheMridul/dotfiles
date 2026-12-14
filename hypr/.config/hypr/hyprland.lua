-- Learn how to configure Hyprland: https://wiki.hypr.land/Configuring/Start/

-- Omarchy's bootstrap keeps path setup out of this user config.
dofile((os.getenv("OMARCHY_PATH") or "/usr/share/omarchy") .. "/default/hypr/bootstrap.lua")

-- Disable all Omarchy default bindings. Add your own in hypr/bindings.lua.
-- omarchy_default_bindings = false
--
-- Or disable only bindings for Omarchy's preinstalled apps/web apps while
-- keeping core window-manager bindings:
-- omarchy_preinstalled_bindings = false

-- Load Omarchy defaults.
-- Your own gestures replace Omarchy's defaults.
omarchy_default_gestures = false

require("default.hypr.omarchy")

-- Put your personal overrides in these files. They're loaded after Omarchy's
-- defaults so package updates can improve the defaults without rewriting your
-- ~/.config/hypr files.
require("hypr.monitors")
require("hypr.input")
require("hypr.bindings")
require("hypr.looknfeel")
require("hypr.autostart")

-- Toggle config flags dynamically.
require("default.hypr.toggles")

-- Add any other personal Hyprland configuration below.
-- o.window("qemu", { workspace = "5" })

-- VA-API decodes on the Intel iGPU, not the dGPU. Omarchy's nvidia.lua sets
-- LIBVA_DRIVER_NAME=nvidia whenever a GSP-capable card is present, but the
-- panel hangs off 00:02.0, so the compositor and every GPU process render on
-- Intel. Chromium then loads nvidia_drv_video.so against /dev/dri/renderD129
-- (Intel), which hangs instead of failing cleanly: garbled frames, black video
-- with sound, and a CPU-decode fallback. Reproduced with ffmpeg on both nodes.
-- Revisit if an external display ever moves the compositor onto the dGPU.
hl.env("LIBVA_DRIVER_NAME", "iHD")

-- Omarchy 4.5.0's startup-cursor.lua disables hyprcursor at login and re-enables
-- it later, but only reloads a theme when HYPRCURSOR_THEME is set. It is unset
-- here, so Hyprland crashed in setCursorFromName on every login (2026-11-06) and
-- fell back to --safe-mode. Plain Xcursor avoids that path. Remove once fixed upstream.
hl.config({ cursor = { enable_hyprcursor = false } })
-- Bibata-Modern-Ice is what hyprcursor auto-picked before; its Xcursor build looks the same.
hl.env("XCURSOR_THEME", "Bibata-Modern-Ice")

-- Fleet's SSH terminals remain opaque inside its Chromium webapp.
local FLEET = { class = "^chrome-.*$", title = "^Fleet$" }
o.window(FLEET, { tag = "-chromium-based-browser" })
o.window(FLEET, { tag = "-default-opacity" })
o.window(FLEET, { opacity = "1.0 1.0" })

-- Brave (class brave-origin) is not matched by Omarchy's browser regex, so it fell
-- through to the 0.985/0.96 default opacity. Keep it fully opaque.
local BRAVE = { class = "^brave-origin$" }
o.window(BRAVE, { tag = "-default-opacity" })
o.window(BRAVE, { opacity = "1.0 1.0" })

-- Frost Brave only while the active tab is claude.ai. Rules see the window title,
-- not the URL. Titles end in "Claude - Brave Origin" or "Claude Code - Brave Origin".
-- Must stay after the opaque BRAVE rule.
local FROSTED_CLAUDE = { class = "^brave-origin$", title = "^(.* [-–—|] )?Claude( Code)? - Brave Origin$" }
o.window(FROSTED_CLAUDE, {
  opacity = "0.80 override 0.80 override 1.0 override",
  no_blur = false,
})

-- The claude.ai web app window has its own class, so no title check is needed.
local FROSTED_CLAUDE_APP = { class = "^brave-claude[.]ai__.*$" }
o.window(FROSTED_CLAUDE_APP, { tag = "-default-opacity" })
o.window(FROSTED_CLAUDE_APP, {
  opacity = "0.80 override 0.80 override 1.0 override",
  no_blur = false,
})

-- Zen draws its own translucent, blurred sidebar (zen.widget.linux.transparency),
-- so keep the window itself opaque; web pages stay solid.
local ZEN = { class = "^zen$" }
o.window(ZEN, { tag = "-default-opacity" })
o.window(ZEN, { opacity = "1.0 override 1.0 override 1.0 override", no_blur = false })


-- Preserve Foot translucency when Hyprland enters fullscreen.
local FROSTED_TERMINAL = { class = "^(foot|footclient)$" }
o.window(FROSTED_TERMINAL, { opacity = "1.0 override 1.0 override 0.8 override" })


-- Keep utility windows readable while revealing the blurred backdrop.
local FROSTED_UTILITIES = { class = "^(org\\.pulseaudio\\.pavucontrol|[Pp]avucontrol)$" }
o.window(FROSTED_UTILITIES, { tag = "-default-opacity" })
o.window(FROSTED_UTILITIES, { opacity = "0.92 override 0.88 override 1.0 override" })

hl.layer_rule({
  match = { namespace = "^(omarchy-menu|omarchy-emojis|omarchy-clipboard|omarchy-keyboard-panel|omarchy-notifications|omarchy-osd|omarchy-reminders|omarchy-network-qr)$" },
  blur = true,
  blur_popups = true,
  ignore_alpha = 0.55,
})


local FROSTED_CODE = { class = "^([Cc]ode|[Cc]ode - [Ii]nsiders|com[.]microsoft[.]VSCode)$" }
o.window(FROSTED_CODE, { tag = "-default-opacity" })
o.window(FROSTED_CODE, {
  opacity = "0.80 override 0.80 override 1.0 override",
  no_blur = false,
})


hl.layer_rule({
  match = { namespace = "^omarchy-bar$" },
  blur = true,
  blur_popups = true,
  ignore_alpha = 0.55,
})

local FROSTED_NEMO = { class = "^([Nn]emo)$" }
o.window(FROSTED_NEMO, { tag = "-default-opacity" })
o.window(FROSTED_NEMO, {
  opacity = "0.80 override 0.80 override 0.80 override",
  no_blur = false,
})

local FROSTED_T3 = { class = "^(com[.]t3tools[.]T3Code|t3code)$" }
o.window(FROSTED_T3, { tag = "-default-opacity" })
o.window(FROSTED_T3, {
  opacity = "0.80 override 0.80 override 0.80 override",
  no_blur = false,
})

-- Windscribe draws its own fixed-size frameless window; tiling stretches it
-- and leaves the rest blank, so let it float at its own size.
o.window({ class = "^Windscribe$" }, { float = true, center = true, border_size = 0 })
