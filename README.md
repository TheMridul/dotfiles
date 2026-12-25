# Dotfiles

My config for an [Omarchy](https://omarchy.org) laptop (Hyprland, fish),
managed with GNU Stow. It started from
[sheikhlimon/dotfiles](https://github.com/sheikhlimon/dotfiles) and has been
rewritten since.

Only what differs from Omarchy's defaults lives here. A file Omarchy already
ships unchanged stays Omarchy's.

## Packages

Each top-level directory is one stow package and mirrors `$HOME`.

| Package | What it holds |
| --- | --- |
| `atuin` | Shell history settings, with the same secret filter as fish |
| `bin` | Personal scripts in `~/.local/bin`: `bar-profile`, `read-aloud` (with `kokoro-say`), `aws-session`, `remote-run`, `monitor-scale`, `workspace-cycle`, `window-transparency-toggle`, `cursor-shake`, `gpu-eject-watch`, `webcam-tune`, `gmail-mailto` |
| `btop` | btop settings |
| `cargo` | Cargo config under `~/.local/share/cargo` |
| `desktop` | Session glue: default apps, browser flags, user dirs, GTK bookmarks, screenshot dir, and launcher entries that hide or override stock ones |
| `fastfetch` | fastfetch layout |
| `fcitx5` | Input method profile and notifications |
| `fish` | Shell config, aliases, `gh` and Copilot wrappers, history secret filter |
| `fontconfig` | Font defaults |
| `foot` | Terminal (the only one installed); pulls in the active Omarchy theme |
| `git` | `~/.gitconfig` and the global ignore file |
| `hypr` | Hyprland overrides: bindings, input, look and feel, monitors, window rules |
| `lazygit` | lazygit settings |
| `mise` | Tool versions |
| `mpv` | Skip script |
| `omarchy` | Shell settings, bar profiles, menu, branding, icons, plugins and backgrounds |
| `opencode` | opencode settings |
| `ripgrep` | `ripgreprc` (fish sets `RIPGREP_CONFIG_PATH`) |
| `starship` | Prompt |
| `systemd` | User services and timers |
| `vscode` | VS Code settings and keybindings |

Five directories are not stow packages:

- `agents`: shared rules (`AGENTS.md`) and skills for every coding agent.
- `claude`: the Claude Code context hook, statusline and a reference copy of
  `settings.json`.
- `fonts`: the Iosevka Konoha build plan and `build.sh`, which builds it and
  installs it to `~/.local/share/fonts/IosevkaKonoha`. Select it with
  `omarchy font set "Iosevka Konoha"`. It has no icons of its own, so Nerd
  Font icons fall back to JetBrainsMono Nerd Font. `NERD=1` patches icons in
  instead (needs `fontforge`). Needs the AUR `ttfautohint`.
- `keyd`: the system keyboard remap, copied to `/etc/keyd` (see After install).
- `scripts`: `install-agent-context.sh` and `check-drift.sh`.

## Install

```fish
git clone https://github.com/TheMridul/dotfiles ~/.dotfiles
cd ~/.dotfiles
stow --no-folding atuin bin btop cargo desktop fastfetch fcitx5 fish fontconfig foot git lazygit mise mpv opencode ripgrep starship systemd vscode
stow --no-folding hypr omarchy   # after merging with the files Omarchy put there
./scripts/install-agent-context.sh
```

Always pass `--no-folding`. Without it stow links whole directories, and every
file a program writes there (fish's `fish_variables`, Omarchy's downloaded
themes) lands inside the repo.

Stow stops on a file that already exists. Move it aside or merge it, then run
stow again. `hypr` and `omarchy` overlap most with what Omarchy installs, so
compare those first.

`scripts/check-drift.sh` lists tracked files that are missing from `$HOME` or
differ from the live copy. It only reads.

### After install

Enable the user services you want:

```fish
systemctl --user enable --now agents-private-sync.timer aws-session.timer
systemctl --user enable easyeffects.service webcam-tune.service
systemctl --user enable --now cursor-shake.service
systemctl --user enable --now gpu-eject-watch.service   # only for the RTX 4050 at PCI 01:00.0
```

The Copilot key is Superwhisper's push-to-talk key. keyd remaps it to F19:

```fish
omarchy pkg add keyd
sudo install -Dm644 ~/.dotfiles/keyd/default.conf /etc/keyd/default.conf
sudo systemctl enable --now keyd
sudo keyd reload
superwhisper shortcuts set hold F19
```

Copy the file again after editing it. It is not a symlink because keyd runs as
root and this repo is writable by the user.

`cursor-shake` enlarges the cursor while you jiggle the mouse, like macOS and
KDE. Hyprland has no such option, so it polls the cursor over IPC. Tune it with
`CURSOR_SHAKE_SIZE` (default 72) and `CURSOR_SHAKE_SENSITIVITY` (default 3.0,
lower triggers sooner) in a `systemctl --user edit cursor-shake` drop-in.

`read-aloud` (`Super+Alt+R`) speaks the primary selection with Kokoro-82M. The
models are too large to track, so fetch them once:

```fish
mkdir -p ~/.local/share/kokoro; cd ~/.local/share/kokoro
python3 -m venv venv
venv/bin/pip install --ignore-requires-python kokoro-onnx
set K https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
curl -fsSLO $K/kokoro-v1.0.onnx -O $K/voices-v1.0.bin
```

Use the fp32 model; the int8 one is about 4.6x slower on CPU. piper
(`yay -S piper-tts-bin`, voice `en_US-lessac-high` in
`~/.local/share/piper-voices`) is the fallback.

The Slay 50 mouse tool (`leash`) and the Deadbeat and LeyMelody bar widgets
come from their own repos and are not tracked here.

## Bar profiles

`bar-profile` switches the Omarchy bar between saved layouts in
`omarchy/.config/omarchy/bar-profiles/`:

```fish
bar-profile list             # * marks the active one
bar-profile toggle           # tide <-> omarchy, also Super+Alt+B
bar-profile use stock        # the unmodified packaged bar
bar-profile save tide        # keep edits to a profile
bar-profile refresh-clones   # after an Omarchy update
```

**Tide** is three floating pills built from the `mridul.tide-*` plugins.
**Omarchy** is the stock bar with personal widgets. **Classic** is the older
full layout. Omarchy and Classic use `mridul.monitor` with the same 1.5× scale
preset as the `monitor-scale` shortcuts.

After an Omarchy update, `bar-profile refresh-clones` updates the display
panel, keeps the 1.5× preset and refreshes Tide's audio, power, Bluetooth,
Tailscale and agents widgets. It saves the old copies in
`~/.config/omarchy/plugins-retired/`. Merge changes to `mridul.network` by
hand to keep the hotspot controls.

## Agent context

`scripts/install-agent-context.sh` wires every installed coding agent to the
same rules and skills, all through symlinks:

- `~/AGENTS.md` comes from `agents/AGENTS.md`; `~/.agents/skills` and
  `~/.agents/README.md` come from `agents/.agents/`.
- Codex, opencode, Copilot and Antigravity (`~/.gemini`) read the rules at
  their own paths, each a link to `~/AGENTS.md`. Claude Code gets one link per skill in
  `~/.claude/skills` and a hook that loads both rule layers.
- It merges a few settings into `~/.claude/settings.json` and owns
  `skillOverrides` there.
- It clones the private `~/.agents` repo when `gh` is signed in.

It needs `jq`, is safe to re-run, and never replaces a file it did not create.
Run it again after adding or removing a skill.

Memories, plans and the machine card (`~/.agents/memory/`, `plans/`,
`MACHINE.md`) hold hostnames, accounts and hardware details, so they live in
the private `~/.agents` repo, never here. `.gitignore` blocks them in case a
copy lands in this tree, and `agents-private-sync.timer` pushes the private
repo daily.
