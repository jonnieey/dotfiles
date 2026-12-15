ZDOTDIR="$HOME/.config/zsh"
EDITOR=nvim
TERMINAL=st
PRIVATE_BROWSER="qutebrowser -T -C $HOME/.config/qutebrowser/config-priv.py $@" 
BROWSER="qutebrowser"

if [ -e $HOME/.nix-profile/etc/profile.d/nix.sh ]; then . $HOME/.nix-profile/etc/profile.d/nix.sh; fi # added by Nix installer
