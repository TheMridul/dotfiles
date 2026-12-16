# Dotfiles — OMARCHY Setup

My personal dotfiles, designed around [OMARCHY](https://omarchy.org).

Based on [sheikhlimon/dotfiles](https://github.com/sheikhlimon/dotfiles), an
excellent Omarchy dotfiles template — per its own philosophy: *"Take anything
and make it your own."* This repo's history starts with a single squashed
import of that base, with my own changes on top.

> 💡 **OMARCHY Philosophy**: Take anything and make it your own. These configs are a starting point - feel free to take, modify, and customize to fit your workflow.

## Features

- 🖥️ Hyprland window manager (native Lua config, Omarchy 4.6)
- 🐚 Omarchy shell: the Tide bar (see below), custom branding, and a cloned monitor panel
- ⚡ Neovim via the official [`omarchy-nvim`](https://github.com/LazyVim/LazyVim) package (package-managed, theme-synced automatically; run `omarchy update` then `omarchy-nvim-refresh` to update)
- 🐟 Fish shell config with Starship setup and personal aliases
- 🕘 Atuin history settings, with the same secret filter as fish's history
- ✨ Starship prompt
- 📊 btop and fastfetch
- 📦 Lazygit config
- 🔎 Ripgrep config
- 🔤 Fontconfig (JetBrainsMono Nerd Font for monospace)
- 🛠️ Tmux configuration with custom keybindings
- 📋 Git configuration
- 💻 VS Code settings and keybindings
- 🔊 `read-aloud`, speaks the current selection with Kokoro-82M on CPU
- 🤖 Shared AI-agent rules and skills for Claude Code, Codex, opencode, Copilot
  CLI and Antigravity, through `AGENTS.md` and `.agents/`

The terminal is [foot](https://codeberg.org/dnkl/foot), the only one installed.
Its configuration is tracked in the `foot` package and includes the active
Omarchy theme at runtime.

## Tide bar

The bar has two main layouts, switched with `bar-profile` (in the `bin` package):

```fish
bar-profile list            # * marks the active one
bar-profile toggle          # tide <-> omarchy, also Super+Alt+B
bar-profile use omarchy      # full Omarchy bar with personal plugins
bar-profile use tide         # separate pills
bar-profile save tide        # save current Tide edits
bar-profile refresh-clones  # after an Omarchy update, see below
```

**Tide** keeps five things fixed: menu, workspaces (numbers for occupied ones,
dots for empty ones, a sliding accent pill), the focused app and title, the
time, and one vitals pill (network, volume, battery, quick settings). Hovering
the time grows it into date, weather and AQI. Everything else sits in the
right-hand lane and appears only when it has something to say: deadbeat jobs,
updates, recording, agent limits, fleet trouble, media, Tailscale and the
IIITD VPN while connected, F1 on race weekends. A lane
chip arrives with its label, folds to its icon after a few seconds and unfolds
on hover; a failed deadbeat job keeps its label. The quick-settings panel
(the gear) holds the sliders, the system tray, and tiles for Bluetooth, the
microphone, DND, night light, stay awake, Tailscale, the VPN, screen
recording, reminders and the Slay 50 mouse battery. Inactive indicators no
longer pop up when the pointer nears the centre; the menu button is the
themridul.in favicon (`mridul.tide-menu`).

`slay50-battery-watch` (in `bin`) wraps the mouse reader and replays the last
report from `~/.cache/slay50-battery.json`, because the reader only listens
and the mouse can go minutes between reports.

The bar is drawn as three floating pills (left, centre, right) by
`mridul.tide-islands`, which hides the full strip and tints the pills and
popups toward the accent, Caelestia style. `mridul.tide-round` rounds every
shell popup, tooltip and control while windows stay square. Both undo their
changes when they are not loaded.

All colours come from the active Omarchy or Aether theme. The pieces are
plugins under `omarchy/.config/omarchy/plugins/mridul.tide-*`, and the layouts
live in `omarchy/.config/omarchy/bar-profiles/`. **Classic** is the earlier
full layout, kept as an extra profile. **Omarchy** uses the standard full bar
with the personal weather, AQI, F1, job, fleet, VPN and battery widgets.
Switching saves edits to the outgoing profile. Profiles also save position
and background; dock, idle and other shell settings stay independent.
`bar-profile use stock` opens the unmodified packaged bar. Search the app
launcher for "Switch bar profile" for mouse-driven switching.

Tide hosts some stock widgets from clones (`mridul.network`, `mridul.audio`,
`mridul.power`, `mridul.bluetooth`, `mridul.tailscale`, `mridul.agents`),
because widgets loaded straight from `/usr/share/omarchy` cannot resolve their
inline components from a user plugin. The clones drift as Omarchy updates, so
run `bar-profile refresh-clones` after one: it keeps the old copies in
`~/.config/omarchy/plugins-retired/`, re-clones, and puts the profile back.
`mridul.monitor` is left alone because it carries personal changes.

The panels inside the vitals pill cannot be reached by `omarchy-shell shell
toggle`, so `hypr/.config/hypr/bindings.lua` rebinds Super+Ctrl+A/B/N/P/D and
Super+Ctrl+Alt+D to each panel's own IPC target, which works on both layouts.

## Installation

**Clone the repository:**

```bash
git clone https://github.com/TheMridul/dotfiles ~/.dotfiles
cd ~/.dotfiles
```

**Install specific configs (example):**

```bash
stow --no-folding hypr
stow --no-folding fish
stow --no-folding starship
```

Install packages selectively. Do not stow `agents`, `claude` or `scripts`:
`scripts/install-agent-context.sh` links the first two (see below), and stow
refuses `agents` anyway because of its absolute links into `/usr/share/omarchy`.
Merge the `hypr` and `omarchy` packages against the current Omarchy defaults
before stowing them.

The Classic and Omarchy bar profiles use the Deadbeat widget
(`io.github.themridul.deadbeat`), which is not tracked here. Install it from
[TheMridul/deadbeat](https://github.com/TheMridul/deadbeat).

The `bin` package installs `read-aloud`, bound to `SUPER + ALT + R` in the
`hypr` package. It speaks whatever is in the primary selection. The models are
far too large to track here, so set them up once:

```bash
# Kokoro-82M, the default engine. Use the fp32 model: the int8 one is 4.6x
# slower on CPU (RTF 0.99 vs 0.21) because ConvInteger has no fast kernel.
mkdir -p ~/.local/share/kokoro && cd ~/.local/share/kokoro
python3 -m venv venv
venv/bin/pip install --ignore-requires-python kokoro-onnx
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -fsSLO "$K/kokoro-v1.0.onnx" -O "$K/voices-v1.0.bin"

# piper, the fallback, used when the venv is missing or READ_ALOUD_ENGINE=piper
yay -S piper-tts-bin
mkdir -p ~/.local/share/piper-voices && cd ~/.local/share/piper-voices
B=https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/high
curl -fsSLO "$B/en_US-lessac-high.onnx" -O "$B/en_US-lessac-high.onnx.json"
```

`--ignore-requires-python` is needed because `kokoro-onnx` caps at Python
`<3.14` while both of its dependencies are `py3-none-any`, so the cap is an
untested upper bound rather than a real incompatibility.

> Make sure to remove or back up existing config files before stowing.

**Always pass `--no-folding`.** Without it, stow replaces a whole config
directory with one symlink pointing into this repo. Any file the program then
writes — fish's `fish_variables`, btop's runtime `btop.conf`, Omarchy's
downloaded themes and installed plugins — lands *inside* the repository and
shows up as untracked noise. `--no-folding` keeps the real directories in place
and symlinks only the tracked files.

## Shared agent context

One agent-neutral layout, in two layers:

- `~/AGENTS.md` (symlinked from `agents/AGENTS.md` here) holds machine- and
  user-wide rules. `~/.agents/skills` points at the shared skills tracked here,
  and `~/.agents/README.md` at `agents/.agents/README.md`.
- `AGENTS.md` at a project root holds that project's context and rules, and
  wins wherever it disagrees with the user-wide file. `.agents/` holds that
  project's skills, references, templates, and memories.
- Every harness reads the same rules file through a symlink at its own path:
  `~/.codex/AGENTS.md`, `~/.config/opencode/AGENTS.md`,
  `~/.copilot/copilot-instructions.md` and `~/.gemini/AGENTS.md`. Claude Code
  uses a small hook, `claude/hooks/load-agent-context.sh`, that points its main
  session and subagents at both layers.
- Codex, opencode and Copilot read `~/.agents/skills` natively. Antigravity
  gets one link to it, and Claude Code gets one link per skill in
  `~/.claude/skills`, because Claude also keeps its synced claude.ai skills in
  that folder.

**Memories are not stored in an agent's private directory.** A project fact goes
in that project's `.agents/memory/`; a machine or user fact goes in
`~/.agents/memory/`. Both are plain Markdown with a `MEMORY.md` index, so every
tool can read them. `~/.agents/memory/`, `~/.agents/plans/` and
`~/.agents/MACHINE.md` are deliberately **not** tracked here, because this
repository is public and they carry hostnames, key fingerprints, and hardware
details. `~/.agents` is a private Git repository of its own instead, and
`agents-private-sync.timer` in the `systemd` package commits and pushes it
daily, with a desktop notification if the push fails.

After cloning this dotfiles repository on a new machine, install the bridge:

```bash
./scripts/install-agent-context.sh
```

The script:

- clones the private `~/.agents` repository when `gh` is signed in;
- links `~/AGENTS.md`, `~/.agents/README.md` and `~/.agents/skills`, and the
  rules file into each installed harness;
- links every skill, the hook and the statusline into `~/.claude`, and merges
  the hook entries and a few settings (auto memory and attribution off, Claude
  in Chrome on) into `~/.claude/settings.json` without replacing the rest. It
  owns `skillOverrides` outright: which skills are hidden or listed by name
  only is set in the script, and stale entries are dropped;
- links the Claude in Chrome and Codex browser native hosts into Brave Origin's
  profile;
- turns off Copilot's memory and co-author trailer;
- enables the private sync timer once the `systemd` package is stowed.

It requires `jq`, is safe to re-run, and refuses to replace a file or symlink
it did not create. Re-run it after adding or removing a skill.

Use the `project-setup` skill to create the
same `AGENTS.md` and `.agents/` layout in future repositories. No project-level
`CLAUDE.md`, `.cursorrules`, or `.cursor/rules` is needed. The other skills in
`agents/.agents/skills/` cover writing style, explanation, review, research,
and AWS and Cloudflare work; each one's `SKILL.md` says when it applies.

## Config recovery copies

The desktop configuration was first copied from the live Omarchy setup on
2026-10-03, before testing a Ryoku conversion, and last refreshed on
2026-11-10. Added packages cover:

- `foot`: terminal settings. The default Alacritty, Kitty, and Neovim
  configs are not included.
- `desktop`: environment overrides, screenshot directory, GTK bookmarks,
  file associations, browser flags, user directories, and volume preferences.
- `systemd` and `wireplumber`: custom user services and Bluetooth audio rules.
- `apps`: selected settings for Fcitx5, imv, mpv, mise, micro, OpenCode, Herdr,
  and OBS. Credentials and application runtime state are excluded.
- `omarchy`: the current shell and menu settings, active hooks, installed
  plugin sources, downloaded themes, and personal backgrounds. Sources are
  retained so local plugin edits survive removal or upstream changes.

The root Git ignore file and the active XDG Git and tmux configs are also
included.

These additions are copies of the live files; existing live files have not
been replaced with symlinks. Refresh the copies before relying on this repo
for a later migration. GitHub contains them only after committing and pushing.
When restoring, compare against the installed Omarchy version and stow only
selected packages with `--no-folding`. Preserve existing files before resolving
stow conflicts. Do not apply Omarchy services or hooks to a Ryoku session.

Restore custom service activation separately when needed:

```fish
systemctl --user enable slay50-battery.service
systemctl --user enable easyeffects.service webcam-tune.service
systemctl --user enable --now agents-private-sync.timer
systemctl --user enable --now aws-session.timer
```

The `bin` package includes the installed `slay50-battery` executable required
by its user service. The other Omarchy/PipeWire service activation links are
managed by their packages and are not copied here. Browser profiles, API keys
and AI-agent private settings remain outside this public
repository, and shared agent memories live in the private `~/.agents`
repository.
