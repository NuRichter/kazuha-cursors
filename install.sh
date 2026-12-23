#!/bin/sh
# Kazuha cursors for Linux and BSD. Installs for the current user, no root needed.
#
#   curl -fsSL https://raw.githubusercontent.com/NuRichter/kazuha-cursors/main/install.sh | sh
#
#   sh install.sh --size 64      pick a pointer size (32, 48, 64 or 96)
#   sh install.sh --file X       use a Kazuha-Linux.tar.xz you already have
#   sh install.sh --remove       put the previous pointer back

set -eu

theme=Kazuha
size=48
file=
remove=
url=https://github.com/NuRichter/kazuha-cursors/releases/latest/download/Kazuha-Linux.tar.xz
icons=${XDG_DATA_HOME:-$HOME/.local/share}/icons
state=${XDG_STATE_HOME:-$HOME/.local/state}/kazuha-cursors
default=$HOME/.icons/default/index.theme

while [ $# -gt 0 ]
do
    if [ "$1" = --size ] && [ $# -gt 1 ]
    then
        size=$2
        shift
    elif [ "$1" = --file ] && [ $# -gt 1 ]
    then
        file=$2
        shift
    elif [ "$1" = --remove ]
    then
        remove=yes
    else
        echo "This option is not known or not complete: $1" >&2
        exit 2
    fi
    shift
done

has() {
    command -v "$1" >/dev/null 2>&1
}

# Every place that may hold a pointer setting on this computer. GNOME, Cinnamon and MATE
# keep it in gsettings, KDE Plasma in kcminputrc and Xfce in xfconf.
places() {
    for schema in org.gnome.desktop.interface org.cinnamon.desktop.interface org.mate.peripherals-mouse
    do
        if has gsettings && gsettings get "$schema" cursor-theme >/dev/null 2>&1
        then
            echo "$schema"
        fi
    done
    for version in 6 5
    do
        if has "kwriteconfig$version" && has "kreadconfig$version"
        then
            echo "kde$version"
        fi
    done
    if has xfconf-query && xfconf-query -c xsettings -l >/dev/null 2>&1
    then
        echo xfce
    fi
}

# get_pointer PLACE prints "PLACE SIZE THEME"
get_pointer() {
    if [ "$1" = xfce ]
    then
        old_theme=$(xfconf-query -c xsettings -p /Gtk/CursorThemeName 2>/dev/null || echo default)
        old_size=$(xfconf-query -c xsettings -p /Gtk/CursorThemeSize 2>/dev/null || echo 24)
    elif [ "${1#kde}" != "$1" ]
    then
        read="kreadconfig${1#kde} --file kcminputrc --group Mouse"
        old_theme=$($read --key cursorTheme --default breeze_cursors)
        old_size=$($read --key cursorSize --default 24)
    else
        old_theme=$(gsettings get "$1" cursor-theme | tr -d "'")
        old_size=$(gsettings get "$1" cursor-size)
    fi
    echo "$1 $old_size $old_theme"
}

# set_pointer PLACE SIZE THEME
set_pointer() {
    if [ "$1" = xfce ]
    then
        xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s "$3"
        xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s "$2"
    elif [ "${1#kde}" != "$1" ]
    then
        write="kwriteconfig${1#kde} --file kcminputrc --group Mouse"
        $write --key cursorTheme "$3"
        $write --key cursorSize "$2"
    else
        gsettings set "$1" cursor-theme "$3"
        gsettings set "$1" cursor-size "$2"
    fi
}

# Tell the desktop that is running right now, so the pointer changes without waiting.
refresh() {
    if has plasma-apply-cursortheme
    then
        plasma-apply-cursortheme "$2" >/dev/null 2>&1 || true
    fi
    if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ] && has hyprctl
    then
        hyprctl setcursor "$2" "$1" >/dev/null 2>&1 || true
    fi
    if [ -n "${SWAYSOCK:-}" ] && has swaymsg
    then
        swaymsg "seat * xcursor_theme \"$2\" $1" >/dev/null 2>&1 || true
    fi
}

if [ -n "$remove" ]
then
    if [ ! -f "$state/previous" ]
    then
        echo "There is nothing to undo. Kazuha is not installed."
        exit 0
    fi
    old_size=24
    old_theme=default
    while read -r place old_size old_theme
    do
        set_pointer "$place" "$old_size" "$old_theme" || true
    done <"$state/previous"
    rm -f "$default"
    if [ -f "$state/index.theme" ]
    then
        mv "$state/index.theme" "$default"
    fi
    if [ -L "$HOME/.icons/$theme" ]
    then
        rm -f "$HOME/.icons/$theme"
    fi
    rm -rf "${icons:?}/$theme" "$state"
    if [ -n "${KDE_FULL_SESSION:-}" ] && has plasma-apply-cursortheme
    then
        plasma-apply-cursortheme "$old_theme" >/dev/null 2>&1 || true
    fi
    echo "Done. Your old pointer is back."
    echo "Log out and back in so every app notices."
    exit 0
fi

if ! has xz
then
    echo "Please install xz first. Most systems call the package xz or xz-utils." >&2
    exit 1
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

if [ -z "$file" ]
then
    file=$work/Kazuha-Linux.tar.xz
    echo "Downloading Kazuha (about 10 MB)..."
    if has curl
    then
        curl -fL --progress-bar "$url" -o "$file"
    elif has wget
    then
        wget -q "$url" -O "$file"
    else
        echo "Please install curl or wget first." >&2
        exit 1
    fi
fi
xz -dc "$file" | tar -xf - -C "$work"

# Remember the old settings once, so that --remove can bring them back.
mkdir -p "$icons" "$HOME/.icons/default"
if [ ! -f "$state/previous" ]
then
    mkdir -p "$state"
    for place in $(places)
    do
        get_pointer "$place"
    done >"$work/previous"
    if [ -f "$default" ]
    then
        cp "$default" "$state/index.theme"
    fi
    mv "$work/previous" "$state/previous"
fi

rm -rf "${icons:?}/$theme"
mv "$work/$theme" "$icons/"
# Older X11 programs only look in ~/.icons.
if [ ! -e "$HOME/.icons/$theme" ]
then
    ln -s "$icons/$theme" "$HOME/.icons/$theme"
fi
printf '[Icon Theme]\nName=Default\nInherits=%s\n' "$theme" >"$default"

for place in $(places)
do
    set_pointer "$place" "$size" "$theme" || true
done
refresh "$size" "$theme"

echo
echo "Done. Kazuha is your pointer now (size $size)."
echo "Log out and back in so every app notices."
if [ -n "${HYPRLAND_INSTANCE_SIGNATURE:-}" ]
then
    echo
    echo "Hyprland forgets this after a restart. Add these two lines to hyprland.conf:"
    echo "  env = XCURSOR_THEME,$theme"
    echo "  env = XCURSOR_SIZE,$size"
fi
if [ -n "${SWAYSOCK:-}" ]
then
    echo
    echo "Sway forgets this after a restart. Add this line to your sway config:"
    echo "  seat * xcursor_theme $theme $size"
fi
