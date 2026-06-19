# If not running interactively, don't do anything (leave this at the top of this file)
[[ $- != *i* ]] && return
fastfetch
# All the default Omarchy aliases and functions
# (don't mess with these directly, just overwrite them here!)
source ~/.local/share/omarchy/default/bash/rc

# Add your own exports, aliases, and functions here.
#
# Make an alias for invoking commands you use constantly
# alias p='python'
alias sofiaInstall="sudo pacman -S"
alias byesofia="poweroff"
alias teto='curl -s https://aniscii.vercel.app/teto'
eval "$(thefuck --alias)"
