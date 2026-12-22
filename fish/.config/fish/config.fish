function fish_greeting
end

# Prompt (~/.config/starship.toml)
if status is-interactive; and command -q starship
    starship init fish | source
end

# Set default for ani-cli as "dub"
set -gx ANI_CLI_MODE dub
# Syntax highlighting for common commands
if command -q bat
    alias cat='bat --paging=never'
end
alias diff='diff --color=auto'
alias ip='ip --color=auto'

# Syntax and completion colours. Named colours follow the terminal palette, which
# foot takes from the active Omarchy theme.
if status is-interactive
    set -g fish_color_normal normal
    set -g fish_color_command blue --bold
    set -g fish_color_keyword magenta --bold
    set -g fish_color_param brmagenta
    set -g fish_color_option bryellow
    set -g fish_color_quote green
    set -g fish_color_redirection brblue --bold
    set -g fish_color_end magenta
    set -g fish_color_error red --bold
    set -g fish_color_escape brcyan
    set -g fish_color_operator cyan
    set -g fish_color_comment normal --dim --italics
    set -g fish_color_autosuggestion normal --dim
    set -g fish_color_search_match --background=brblack brwhite --bold
    set -g fish_color_selection --background=brblack normal --bold
    set -g fish_color_valid_path --underline
    set -g fish_color_cancel red --reverse
    set -g fish_pager_color_progress magenta --bold
    set -g fish_pager_color_prefix blue --bold
    set -g fish_pager_color_completion normal
    set -g fish_pager_color_description normal --dim
    set -g fish_pager_color_selected_background --background=brblack
    set -g fish_pager_color_selected_prefix brwhite --bold
    set -g fish_pager_color_selected_completion brwhite --bold
    set -g fish_pager_color_selected_description normal
end
