-- Keep only your personal input overrides here. Uncommented settings below
-- replace Omarchy's defaults.

-- Keyboard layout and options.
-- See https://wiki.hypr.land/Configuring/Basics/Variables/#input
-- hl.config({
--   input = {
--     -- Use multiple keyboard layouts and switch between them with Left Alt + Right Alt.
--     kb_layout = "us,dk,eu",
--     kb_options = "compose:caps,shift:both_capslock_cancel,grp:alts_toggle",
--
--     -- Use a specific keyboard variant if needed (e.g. intl for international keyboards).
--     kb_variant = "intl",
--
--     -- Change speed of keyboard repeat.
--     repeat_rate = 40,
--     repeat_delay = 250,
--
--     -- Start with numlock on by default.
--     numlock_by_default = true,
--
--     -- Increase sensitivity for mouse/trackpad (default: 0).
--     sensitivity = 0.35,
--
--     -- Turn off mouse acceleration (default: adaptive).
--     accel_profile = "flat",
--
--     touchpad = {
--       -- Use natural (inverse) scrolling.
--       natural_scroll = true,
--
--       -- Use two-finger clicks for right-click instead of lower-right corner.
--       clickfinger_behavior = true,
--
--       -- Control the speed of your scrolling.
--       scroll_factor = 0.4,
--
--       -- Enable the touchpad while typing.
--       disable_while_typing = false,
--
--       -- Left-click-and-drag with three fingers.
--       drag_3fg = 1,
--     },
--   },
-- })

hl.config({
  input = {
    kb_layout = "us",
    kb_options = "",

    -- Keyboard repeat speed.
    repeat_rate = 30,
    repeat_delay = 300,

    -- Slightly increased pointer sensitivity.
    sensitivity = 0.20,

    touchpad = {
      -- Natural (inverse) scrolling.
      natural_scroll = true,
      scroll_factor = 1.0,
    },
  },
})

-- App-specific touchpad scroll speeds.
-- o.window("(Alacritty|kitty|foot)", { scroll_touchpad = 1.5 })

-- Enable touchpad gestures for changing workspaces.
-- See https://wiki.hypr.land/Configuring/Advanced-and-Cool/Gestures/
-- hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })

-- Enable touchpad gestures for moving focus (helpful on scrolling layout).
-- hl.gesture({ fingers = 3, direction = "left", action = function() hl.dispatch(hl.dsp.focus({ direction = "l" })) end })
-- hl.gesture({ fingers = 3, direction = "right", action = function() hl.dispatch(hl.dsp.focus({ direction = "r" })) end })

-- Stage plugin: swipe up opens the overview; swipe down hides it.
hl.gesture({ fingers = 3, direction = "up", action = function() hl.exec_cmd("omarchy-shell shell toggle zzwong.stage") end })
hl.gesture({ fingers = 3, direction = "down", action = function() hl.exec_cmd("omarchy-shell shell hide zzwong.stage") end })

-- 3-finger horizontal swipe: 1:1 workspace switch (left = prev, right = next).
hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })

-- Caps Lock acts as Escape only while a foot window running nvim is focused.
-- fish and nvim put "nvim" at the start of the window title.
local caps_is_escape = false

local function update_caps()
  local window = hl.get_active_window()
  local in_nvim = window ~= nil
    and (window.class == "foot" or window.class == "footclient")
    and (window.title or ""):match("^n?vim%f[%W]") ~= nil

  if in_nvim ~= caps_is_escape then
    caps_is_escape = in_nvim
    hl.config({ input = { kb_options = in_nvim and "caps:escape" or "" } })
  end
end

hl.on("window.active", update_caps)
hl.on("window.title", update_caps)
hl.on("config.reloaded", update_caps)
