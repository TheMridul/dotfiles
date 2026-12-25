-- Keep only your personal keybinding overrides here. Add new bindings or
-- unbind defaults before replacing them.

-- See current bindings and descriptions:
--   omarchy menu keybindings --print

-- To disable every Omarchy default binding, set this in
-- ~/.config/hypr/hyprland.lua before require("default.hypr.omarchy"), then add
-- only the bindings you want below:
--   omarchy_default_bindings = false

-- To disable all preinstalled app/webapp bindings, set:
--   omarchy_preinstalled_bindings = false

-- Add a new binding.
-- o.bind("SUPER + SHIFT + R", "SSH", "alacritty -e ssh your-server")

-- Change an existing binding by unbinding it first, then binding the key again.
-- This example changes SUPER+SPACE from the launcher to the Omarchy root menu.
-- hl.unbind("SUPER + SPACE")
-- o.bind("SUPER + SPACE", "Omarchy menu", "omarchy-menu toggle root")

-- Disable a default binding without replacing it.
-- hl.unbind("SUPER + SHIFT + B")

-- Logitech MX Keys examples:
-- o.bind("SUPER + SHIFT + S", nil, "omarchy-capture-screenshot")
-- o.bind("SUPER + PERIOD", nil, "omarchy-shell shell toggle omarchy.emojis")

-- Personal application bindings.
hl.unbind("SUPER + C")
o.bind("SUPER + C", "VS Code", { launch = "code", focus = "^([Cc]ode)$" })

o.bind("SUPER + A", "Claude", { webapp = "https://claude.ai" })
hl.unbind("SUPER + SHIFT + A")
o.bind("SUPER + SHIFT + A", "Claude Code", { tui = "claude", focus = true })

hl.unbind("SUPER + SHIFT + M")
o.bind("SUPER + SHIFT + M", "Music (YouTube Music)", { webapp = "https://music.youtube.com", focus = true })

hl.unbind("SUPER + SHIFT + SLASH")
o.bind("SUPER + SHIFT + SLASH", "Passwords (Bitwarden)", { launch = "bitwarden-desktop", focus = "^([Bb]itwarden)$" })

o.bind("SUPER + SHIFT + ESCAPE", "System monitor (btop)", { tui = "btop", focus = true })
o.bind("SUPER + SHIFT + H", "Network (nmtui)", { tui = "nmtui", focus = true })

-- Google Maps webapp removed; free its bind.
hl.unbind("SUPER + SHIFT + S")

-- Drop Omarchy's HEY binds; email goes to Gmail instead.
hl.unbind("SUPER + SHIFT + C")
hl.unbind("SUPER + SHIFT + ALT + E")
hl.unbind("SUPER + SHIFT + E")
o.bind("SUPER + SHIFT + E", "Email (Gmail)", { webapp = "https://mail.google.com", focus = true })

o.bind("SUPER + SHIFT + V", "Fleet (VPS manager)", os.getenv("HOME") .. "/.local/bin/fleet")
o.bind("SUPER + SHIFT + ALT + RETURN", "Browser (private)", { omarchy = "browser --private" })
o.bind("SUPER + SHIFT + Z", "Zen Browser", { launch = "zen-browser", focus = "^(zen)$" })

-- Read the selection aloud (Kokoro, piper as fallback). Reads PRIMARY via wl-paste rather than
-- faking Ctrl+C, so it works in native Wayland windows. Press again to stop.
o.bind("SUPER + ALT + R", "Read aloud", os.getenv("HOME") .. "/.local/bin/read-aloud")

-- Push-to-talk is the Copilot key: keyd sends F19 and Superwhisper binds it.
-- Omarchy also binds Right Alt to dictation, which broke Right Alt + arrows
-- (back and forward in the browser).
hl.unbind("ALT + Alt_R")

-- Super+` opens T3 Code, or focuses it when it is already running.
hl.unbind("SUPER + grave")
-- Omarchy 4.6 binds its Quake console (default agent, Claude) by keycode on the same key.
hl.unbind("SUPER + code:49")
o.bind("SUPER + grave", "T3 Code (Nightly)", [[omarchy-launch-or-focus t3code "uwsm-app -- t3code-nightly"]])

-- Tide bar: the network, audio, power, Bluetooth and display panels live
-- inside the vitals pill, where `shell toggle` cannot find them. Their own IPC
-- targets work there and on the classic bar alike.
for _, panel in ipairs({
  { "SUPER + CTRL + A", "Audio", "omarchy.audio" },
  { "SUPER + CTRL + B", "Bluetooth", "omarchy.bluetooth" },
  { "SUPER + CTRL + N", "Network", "omarchy.network" },
  { "SUPER + CTRL + P", "Power", "omarchy.power" },
  { "SUPER + CTRL + D", "Display", "omarchy.monitor" },
}) do
  hl.unbind(panel[1])
  o.bind(panel[1], panel[2], "omarchy-shell " .. panel[3] .. " toggle")
end

hl.unbind("SUPER + CTRL + ALT + D")
o.bind("SUPER + CTRL + ALT + D", "Calendar", { launch = "gnome-calendar", focus = "^(org.gnome.Calendar)$" })

-- Flip the bar between the Tide and classic layouts.
o.bind("SUPER + ALT + B", "Toggle bar layout", "bar-profile toggle")

-- Omarchy's own steps use 1.6; monitor-scale uses 1.5 in its place.
hl.unbind("SUPER + SLASH")
o.bind("SUPER + SLASH", "Monitor scaling up", os.getenv("HOME") .. "/.local/bin/monitor-scale up")
hl.unbind("SUPER + ALT + SLASH")
o.bind("SUPER + ALT + SLASH", "Monitor scaling down", os.getenv("HOME") .. "/.local/bin/monitor-scale down")

-- daWg Slay 50 side buttons: Forward (Key 4) and Back (Key 5) step through
-- workspaces 1-5 plus any other occupied one, wrapping at the ends. The mouse
-- must send its stock Forward/Back buttons (mouse:276/275) for these to fire.
o.bind("mouse:276", "Next workspace (mouse side button)", os.getenv("HOME") .. "/.local/bin/workspace-cycle next")
o.bind("mouse:275", "Previous workspace (mouse side button)", os.getenv("HOME") .. "/.local/bin/workspace-cycle prev")
-- The binds above swallow only the press. With the cursor no longer warping on
-- a workspace switch (looknfeel.lua), the release reached the window left
-- behind, and browsers go back/forward on release. Swallow the release too.
for _, button in ipairs({ "mouse:276", "mouse:275" }) do
  o.bind(button, "Swallow side button release", function() end, { release = true })
end

-- Omarchy's toggle cannot make foot solid, since foot draws its own transparency.
o.rebind("SUPER + BACKSPACE", "Toggle transparency on a window", os.getenv("HOME") .. "/.local/bin/window-transparency-toggle")
