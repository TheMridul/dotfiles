-- Personal input overrides, loaded after Omarchy's defaults.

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
