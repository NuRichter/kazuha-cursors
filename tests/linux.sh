#!/bin/sh
# Install the theme, look it up the way programs do, remove it, and compare the settings.
#
#   sh tests/linux.sh Kazuha-Linux.tar.xz
set -eu

# Use an empty home folder. The settings service has to start inside it as well,
# or it would keep writing to the real one.
if [ -z "${FRESH_HOME:-}" ]
then
    FRESH_HOME=yes
    HOME=$(mktemp -d)
    export HOME FRESH_HOME
    exec dbus-run-session -- sh "$0" "$@"
fi

settings() {
    for schema in org.gnome.desktop.interface org.cinnamon.desktop.interface org.mate.peripherals-mouse
    do
        echo "$schema $(gsettings get "$schema" cursor-theme 2>/dev/null || echo missing)" \
            "$(gsettings get "$schema" cursor-size 2>/dev/null || echo missing)"
    done
    for version in 5 6
    do
        if command -v "kreadconfig$version" >/dev/null
        then
            read="kreadconfig$version --file kcminputrc --group Mouse"
            echo "kde$version $($read --key cursorTheme --default breeze_cursors)" \
                "$($read --key cursorSize --default 24)"
        fi
    done
    if command -v xfconf-query >/dev/null
    then
        echo "xfce $(xfconf-query -c xsettings -p /Gtk/CursorThemeName)" \
            "$(xfconf-query -c xsettings -p /Gtk/CursorThemeSize)"
    fi
}

gsettings set org.gnome.desktop.interface cursor-theme "Some Old Theme"
if command -v xfconf-query >/dev/null
then
    xfconf-query -c xsettings -p /Gtk/CursorThemeName -n -t string -s "Another Theme"
    xfconf-query -c xsettings -p /Gtk/CursorThemeSize -n -t int -s 16
fi
settings >before.txt

sh install.sh --file "$1"
sh install.sh --file "$1" --size 64
settings | tee during.txt
if grep -v missing during.txt | grep -qv "Kazuha.* 64$"
then
    echo "A desktop did not get the new pointer"
    exit 1
fi
python3 tests/linux.py "$HOME/.local/share/icons" Kazuha
python3 tests/linux.py "$HOME/.icons" default

sh install.sh --remove
settings >after.txt
if [ "$(cat before.txt)" != "$(cat after.txt)" ]
then
    echo "The old settings are not back:"
    cat after.txt
    exit 1
fi
if find "$HOME" -iname "*kazuha*" | grep .
then
    echo "Removing left something behind"
    exit 1
fi
echo "Installed, found and removed without a trace"
