#!/bin/bash
set -e

ENV_PREFIX="export DISPLAY=:0.0 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/1000/bus XDG_RUNTIME_DIR=/run/user/1000"

# Apply xfconf settings as user medion
su - medion -c "$ENV_PREFIX
# 1. DPI and scaling
xfconf-query -c xsettings -p /Xft/DPI -s 144
xfconf-query -c xsettings -p /Xfce/LastCustomDPI -s 144
xfconf-query -c xsettings -p /Gtk/FontName -s 'Sans 11'
xfconf-query -c xsettings -p /Gtk/CursorThemeSize -s 48

# 2. XFWM4 Window Manager (Large touch buttons)
xfconf-query -c xfwm4 -p /general/theme -s Default-hdpi
xfconf-query -c xfwm4 -p /general/title_font -s 'Sans Bold 13'
xfconf-query -c xfwm4 -p /general/button_spacing -s 8
xfconf-query -c xfwm4 -p /general/double_click_time -s 400
xfconf-query -c xfwm4 -p /general/double_click_distance -s 15

# 3. XFCE Panel (Taller panel for touch)
xfconf-query -c xfce4-panel -p /panels/panel-1/size -s 54
xfconf-query -c xfce4-panel -p /panels/panel-1/icon-size -s 28

# 4. Desktop (larger icons and single click)
xfconf-query -c xfce4-desktop -p /desktop-icons/icon-size -n -t int -s 64 || true
xfconf-query -c xfce4-desktop -p /desktop-icons/single-click -n -t bool -s true || true

# 5. Thunar single click
xfconf-query -c thunar -p /misc-single-click -n -t bool -s true || true
"

# 6. Install GTK CSS
mkdir -p /home/medion/.config/gtk-3.0
cat << 'EOFCSS' > /home/medion/.config/gtk-3.0/gtk.css
/* Touch-friendly styling for tablet */
scrollbar slider {
    min-width: 22px;
    min-height: 22px;
    border-radius: 11px;
}
scrollbar.vertical {
    min-width: 24px;
}
scrollbar.horizontal {
    min-height: 24px;
}
scrollbar button {
    min-width: 24px;
    min-height: 24px;
}

/* Touch targets: buttons, entries, combo-boxes */
button {
    min-height: 38px;
    min-width: 38px;
    padding: 6px 12px;
}

entry {
    min-height: 38px;
    padding: 6px 10px;
}

combobox button {
    min-height: 38px;
}

treeview check, treeview radio {
    min-height: 24px;
    min-width: 24px;
}

checkbutton check, radiobutton radio {
    min-height: 22px;
    min-width: 22px;
}
EOFCSS
chown -R medion:medion /home/medion/.config/gtk-3.0

echo "Touch UI settings applied successfully."
