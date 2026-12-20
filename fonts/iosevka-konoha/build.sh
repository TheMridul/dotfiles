#!/usr/bin/env bash
# Build Iosevka Konoha from private-build-plans.toml and install it to
# ~/.local/share/fonts/IosevkaKonoha.
#
# The font ships without icons on purpose. Omarchy's fontconfig puts
# JetBrainsMono Nerd Font behind it in the monospace chain, so every Nerd Font
# icon falls through to JetBrains and stays one consistent size.
#
# NERD=1 also patches the icons in, as "IosevkaKonoha Nerd Font" and
# "IosevkaKonoha Nerd Font Mono" (needs fontforge).
#
# Needs: git, node, npm, ttfautohint (AUR).
set -euo pipefail

IOSEVKA_TAG="${IOSEVKA_TAG:-v34.9.2}"
JOBS="${JOBS:-8}"
NERD="${NERD:-0}"

here="$(cd "$(dirname "$0")" && pwd)"
work="${XDG_CACHE_HOME:-$HOME/.cache}/iosevka-konoha"
dest="${XDG_DATA_HOME:-$HOME/.local/share}/fonts/IosevkaKonoha"

need=(git node npm ttfautohint)
[ "$NERD" = 1 ] && need+=(fontforge curl unzip gh)
for bin in "${need[@]}"; do
  command -v "$bin" >/dev/null || { echo "missing: $bin" >&2; exit 1; }
done

mkdir -p "$work"
if [ ! -d "$work/iosevka/.git" ]; then
  git clone --depth 1 --branch "$IOSEVKA_TAG" https://github.com/be5invis/Iosevka.git "$work/iosevka"
else
  git -C "$work/iosevka" fetch --depth 1 origin tag "$IOSEVKA_TAG"
  git -C "$work/iosevka" checkout -q "$IOSEVKA_TAG"
fi

cp "$here/private-build-plans.toml" "$work/iosevka/private-build-plans.toml"
(cd "$work/iosevka" && npm ci --no-audit --no-fund && npm run build -- --jCmd="$JOBS" ttf::IosevkaKonoha)

out="$work/out"
rm -rf "$out" && mkdir -p "$out"
cp "$work"/iosevka/dist/IosevkaKonoha/TTF/*.ttf "$out"/

if [ "$NERD" = 1 ]; then
  NERD_TAG="${NERD_TAG:-$(gh api repos/ryanoasis/nerd-fonts/releases/latest --jq .tag_name)}"
  patcher="$work/font-patcher-$NERD_TAG"
  if [ ! -f "$patcher/font-patcher" ]; then
    mkdir -p "$patcher"
    curl -fsSL -o "$patcher.zip" "https://github.com/ryanoasis/nerd-fonts/releases/download/$NERD_TAG/FontPatcher.zip"
    unzip -q -o "$patcher.zip" -d "$patcher"
  fi

  # Arch's fontforge can lag behind woff2 and look for an older soname. Point
  # the missing names at the installed libraries from a private dir.
  shim="$work/libshim"
  mkdir -p "$shim"
  for lib in $(ldd "$(command -v fontforge)" | awk '/libwoff2.*not found/ {print $1}'); do
    base="${lib%%.so*}"
    real="$(ls /usr/lib/"$base".so.* 2>/dev/null | head -1)"
    [ -n "$real" ] && ln -sf "$real" "$shim/$lib"
  done
  export LD_LIBRARY_PATH="$shim${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

  export patcher out
  patch_one() {
    fontforge -quiet -script "$patcher/font-patcher" --complete $1 --quiet --no-progressbars \
      --outputdir "$out" "$2"
  }
  export -f patch_one
  for ttf in "$work"/iosevka/dist/IosevkaKonoha/TTF/*.ttf; do
    printf '%s\0%s\0' "" "$ttf"
    printf '%s\0%s\0' "--mono" "$ttf"
  done | xargs -0 -n2 -P "$JOBS" bash -c 'patch_one "$0" "$1"'
fi

rm -rf "$dest" && mkdir -p "$dest"
cp "$out"/*.ttf "$dest"/
fc-cache -f "$dest"
fc-list : family | grep -i konoha | sort -u
