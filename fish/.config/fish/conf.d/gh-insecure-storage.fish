# gh keeps its token in ~/.config/gh/hosts.yml (mode 600), never in the keyring.
# konoha autologins, so PAM never unlocks the gnome-keyring "login" collection,
# and any gh call that reads a token from it waits forever for a hidden unlock
# prompt. "gh auth login" and "gh auth refresh" default to the keyring, so add
# --insecure-storage and hide the session bus from them.
function gh --wraps gh
    if test "$argv[1]" = auth; and contains -- "$argv[2]" login refresh
        if not contains -- --insecure-storage $argv
            set argv $argv[1..2] --insecure-storage $argv[3..]
        end
        env DBUS_SESSION_BUS_ADDRESS=unix:path=/nonexistent gh $argv
        return
    end
    command gh $argv
end
