#!/usr/bin/env python3
import sys
import subprocess
import threading
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GLib", "2.0")
from gi.repository import Gtk, GLib, Pango

class WifiSelectorApp(Gtk.Window):
    def __init__(self):
        super().__init__(title="Бездротові мережі Wi-Fi")
        self.set_default_size(560, 480)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_border_width(12)

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(main_box)

        # Header toolbar
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        main_box.pack_start(header_box, False, False, 0)

        title_label = Gtk.Label()
        title_label.set_markup("<b><span size='large'>Доступні мережі Wi-Fi</span></b>")
        title_label.set_xalign(0)
        header_box.pack_start(title_label, True, True, 0)

        self.btn_refresh = Gtk.Button(label="🔄 Оновити")
        self.btn_refresh.connect("clicked", self.on_refresh_clicked)
        header_box.pack_start(self.btn_refresh, False, False, 0)

        self.btn_editor = Gtk.Button(label="⚙ Налаштування")
        self.btn_editor.connect("clicked", self.on_editor_clicked)
        header_box.pack_start(self.btn_editor, False, False, 0)

        # Status banner
        self.status_label = Gtk.Label(label="Сканування ефіру...")
        self.status_label.set_xalign(0)
        main_box.pack_start(self.status_label, False, False, 0)

        # Scrolled window with networks list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.set_min_content_height(340)
        main_box.pack_start(scrolled, True, True, 0)

        self.listbox = Gtk.ListBox()
        self.listbox.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.listbox)

        self.show_all()
        self.scan_networks()

    def on_refresh_clicked(self, widget):
        self.btn_refresh.set_sensitive(False)
        self.status_label.set_text("Пошук мереж...")
        threading.Thread(target=self._scan_thread, daemon=True).start()

    def on_editor_clicked(self, widget):
        subprocess.Popen(["nm-connection-editor"])

    def scan_networks(self):
        self.btn_refresh.set_sensitive(False)
        self.status_label.set_text("Пошук мереж...")
        threading.Thread(target=self._scan_thread, daemon=True).start()

    def _scan_thread(self):
        try:
            subprocess.run(["nmcli", "device", "wifi", "rescan"], capture_output=True, timeout=5)
        except Exception:
            pass
        
        proc = subprocess.run(
            ["nmcli", "-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list"],
            capture_output=True, text=True
        )
        
        networks = []
        seen = set()
        for line in proc.stdout.splitlines():
            parts = line.split(":")
            if len(parts) >= 4:
                in_use = parts[0] == "*"
                ssid = parts[1]
                signal = parts[2]
                sec = parts[3] if parts[3] else "Відкрита"
                if not ssid or ssid in seen:
                    continue
                seen.add(ssid)
                networks.append({"in_use": in_use, "ssid": ssid, "signal": signal, "security": sec})

        GLib.idle_add(self._update_ui_list, networks)

    def _update_ui_list(self, networks):
        for child in self.listbox.get_children():
            self.listbox.remove(child)

        if not networks:
            row = Gtk.ListBoxRow()
            lbl = Gtk.Label(label="Мереж не знайдено. Спробуйте оновити.")
            lbl.set_padding(12, 12)
            row.add(lbl)
            self.listbox.add(row)
        else:
            for net in networks:
                row = Gtk.ListBoxRow()
                row_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
                row_box.set_border_width(8)
                row.add(row_box)

                # Icon/Signal
                sig_val = int(net["signal"]) if net["signal"].isdigit() else 50
                sig_text = f"📶 {sig_val}%"
                sig_label = Gtk.Label(label=sig_text)
                sig_label.set_width_chars(6)
                row_box.pack_start(sig_label, False, False, 0)

                # SSID and Security
                info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
                ssid_lbl = Gtk.Label()
                if net["in_use"]:
                    ssid_lbl.set_markup(f"<b><span color='#2e7d32'>{net['ssid']}</span> (Підключено)</b>")
                else:
                    ssid_lbl.set_markup(f"<b>{net['ssid']}</b>")
                ssid_lbl.set_xalign(0)
                info_box.pack_start(ssid_lbl, False, False, 0)

                sec_lbl = Gtk.Label(label=f"Захист: {net['security']}")
                sec_lbl.set_xalign(0)
                info_box.pack_start(sec_lbl, False, False, 0)

                row_box.pack_start(info_box, True, True, 0)

                # Action button
                if net["in_use"]:
                    btn = Gtk.Button(label="Активно")
                    btn.set_sensitive(False)
                else:
                    btn = Gtk.Button(label="Підключити")
                    btn.connect("clicked", self.on_connect_clicked, net)
                btn.set_size_request(110, 42)
                row_box.pack_start(btn, False, False, 0)

                self.listbox.add(row)

        self.listbox.show_all()
        self.btn_refresh.set_sensitive(True)
        self.status_label.set_text(f"Знайдено мереж: {len(networks)}")

    def on_connect_clicked(self, widget, net):
        ssid = net["ssid"]
        security = net["security"]

        # Check if saved connection exists
        proc = subprocess.run(["nmcli", "-t", "-f", "NAME", "connection", "show"], capture_output=True, text=True)
        saved = [line.strip() for line in proc.stdout.splitlines()]

        if ssid in saved or "відкрита" in security.lower() or "--" in security:
            self.do_connect(ssid, None)
        else:
            # Prompt for password
            dialog = Gtk.Dialog(
                title=f"Пароль до {ssid}",
                parent=self,
                flags=Gtk.DialogFlags.MODAL | Gtk.DialogFlags.DESTROY_WITH_PARENT
            )
            dialog.add_button("Скасувати", Gtk.ResponseType.CANCEL)
            dialog.add_button("Підключити", Gtk.ResponseType.OK)
            dialog.set_default_response(Gtk.ResponseType.OK)
            dialog.set_border_width(12)

            box = dialog.get_content_area()
            box.set_spacing(8)
            lbl = Gtk.Label(label=f"Введіть пароль для мережі \"{ssid}\":")
            lbl.set_xalign(0)
            box.pack_start(lbl, False, False, 0)

            entry = Gtk.Entry()
            entry.set_visibility(False)
            entry.set_size_request(260, 40)
            box.pack_start(entry, False, False, 0)

            chk = Gtk.CheckButton(label="Показати пароль")
            def on_toggled(button):
                entry.set_visibility(button.get_active())
            chk.connect("toggled", on_toggled)
            box.pack_start(chk, False, False, 0)

            dialog.show_all()
            response = dialog.run()
            pwd = entry.get_text()
            dialog.destroy()

            if response == Gtk.ResponseType.OK and pwd:
                self.do_connect(ssid, pwd)

    def do_connect(self, ssid, password):
        self.status_label.set_text(f"Підключення до {ssid}...")
        self.btn_refresh.set_sensitive(False)

        def _connect_worker():
            if password:
                cmd = ["nmcli", "dev", "wifi", "connect", ssid, "password", password]
            else:
                cmd = ["nmcli", "dev", "wifi", "connect", ssid]
            res = subprocess.run(cmd, capture_output=True, text=True)
            GLib.idle_add(self._on_connect_done, ssid, res.returncode, res.stdout, res.stderr)

        threading.Thread(target=_connect_worker, daemon=True).start()

    def _on_connect_done(self, ssid, retcode, stdout, stderr):
        if retcode == 0:
            msg = Gtk.MessageDialog(
                parent=self,
                flags=Gtk.DialogFlags.MODAL,
                type=Gtk.MessageType.INFO,
                buttons=Gtk.ButtonsType.OK,
                message_format=f"Успішно підключено до {ssid}!"
            )
            msg.run()
            msg.destroy()
        else:
            err_msg = stderr.strip() or stdout.strip() or "Невідома помилка"
            msg = Gtk.MessageDialog(
                parent=self,
                flags=Gtk.DialogFlags.MODAL,
                type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.OK,
                message_format=f"Помилка підключення до {ssid}:\n{err_msg}"
            )
            msg.run()
            msg.destroy()

        self.scan_networks()

def main():
    app = WifiSelectorApp()
    app.connect("destroy", Gtk.main_quit)
    Gtk.main()

if __name__ == "__main__":
    main()
