#!/usr/bin/env python3

import os
os.environ["GDK_BACKEND"] = "x11"

import gi
gi.require_version('Gtk', '3.0')
gi.require_version('GdkPixbuf', '2.0')
from gi.repository import Gtk, GLib, Gdk, GdkPixbuf
import subprocess
import urllib.request
import tempfile

BG = "#1e142e"
FG = "#ab92fc"
ART_SIZE = 72

class MusicPanel(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)
        self.set_title("music-panel")
        self.set_decorated(False)
        self.set_resizable(False)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_keep_above(True)
        self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
        self.set_accept_focus(True)
        self.set_position(Gtk.WindowPosition.NONE)
        self.stick()

        self.tmp_art = None

        screen = Gdk.Screen.get_default()
        css = f"""
        window {{
            background-color: {BG};
            border: 1px solid {FG};
            border-radius: 8px;
        }}
        button {{
            background-color: {BG};
            color: {FG};
            border: 1px solid {FG};
            border-radius: 6px;
            padding: 4px 10px;
            font-size: 16px;
            font-family: 'JetBrainsMono Nerd Font';
            min-width: 36px;
            min-height: 26px;
        }}
        button:hover {{
            background-color: {FG};
            color: {BG};
        }}
        #track-label {{
            color: {FG};
            font-family: 'JetBrainsMono Nerd Font';
            font-size: 11px;
        }}
        #artist-label {{
            color: #7a5fc0;
            font-family: 'JetBrainsMono Nerd Font';
            font-size: 10px;
        }}
        """
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode())
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        main_hbox = Gtk.Box(spacing=8)
        main_hbox.set_border_width(6)

        self.art_image = Gtk.Image()
        self.art_image.set_size_request(ART_SIZE, ART_SIZE)
        main_hbox.pack_start(self.art_image, False, False, 0)

        right_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        right_vbox.set_valign(Gtk.Align.CENTER)

        self.track_label = Gtk.Label(label="", name="track-label")
        self.track_label.set_ellipsize(True)
        self.track_label.set_xalign(0)
        right_vbox.pack_start(self.track_label, False, False, 0)

        self.artist_label = Gtk.Label(label="", name="artist-label")
        self.artist_label.set_ellipsize(True)
        self.artist_label.set_xalign(0)
        right_vbox.pack_start(self.artist_label, False, False, 0)

        btn_hbox = Gtk.Box(spacing=4, homogeneous=True)
        btn_hbox.set_halign(Gtk.Align.CENTER)
        btn_hbox.set_margin_top(4)

        btn_prev = Gtk.Button(label="󰒮")
        btn_prev.connect("clicked", lambda _: self.run_playerctl("previous"))
        btn_hbox.pack_start(btn_prev, False, False, 0)

        self.btn_play = Gtk.Button(label="")
        self.btn_play.connect("clicked", lambda _: self.run_playerctl("play-pause"))
        btn_hbox.pack_start(self.btn_play, False, False, 0)

        btn_next = Gtk.Button(label="󰒭")
        btn_next.connect("clicked", lambda _: self.run_playerctl("next"))
        btn_hbox.pack_start(btn_next, False, False, 0)

        right_vbox.pack_start(btn_hbox, False, False, 0)
        main_hbox.pack_start(right_vbox, True, True, 0)

        self.add(main_hbox)

        self.connect("key-press-event", self.on_key_press)
        self.connect("destroy", self.on_destroy)

        GLib.idle_add(self.load_metadata)
        self.timeout_id = GLib.timeout_add_seconds(10, self.on_timeout)

    def show_and_position(self):
        display = Gdk.Display.get_default()
        monitor = display.get_monitor(0)
        geo = monitor.get_geometry()

        w, h = 380, 90
        pos_x = geo.x + geo.width - w - 8
        pos_y = geo.y + 30

        self.set_default_size(w, h)
        self.move(pos_x, pos_y)
        self.show_all()
        self.present()
        GLib.timeout_add(100, self.do_present)

    def do_present(self):
        self.present()
        return False

    def load_metadata(self):
        self.refresh()
        return False

    def get_art_path(self):
        try:
            result = subprocess.run(
                ["playerctl", "metadata", "mpris:artUrl"],
                capture_output=True, text=True, timeout=2
            )
            url = result.stdout.strip()
            if not url:
                return None

            if url.startswith("file://"):
                path = url[7:]
                if os.path.exists(path):
                    return path
                return None

            tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False)
            self.tmp_art = tmp.name
            urllib.request.urlretrieve(url, tmp.name)
            return tmp.name
        except Exception:
            return None

    def load_art_image(self, art_path):
        try:
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_size(art_path, ART_SIZE, ART_SIZE)
            self.art_image.set_from_pixbuf(pixbuf)
        except Exception:
            self.art_image.clear()

    def get_metadata(self):
        try:
            title = subprocess.run(
                ["playerctl", "metadata", "xesam:title"],
                capture_output=True, text=True, timeout=2
            ).stdout.strip()
            artist = subprocess.run(
                ["playerctl", "metadata", "xesam:artist"],
                capture_output=True, text=True, timeout=2
            ).stdout.strip()
            return title, artist
        except Exception:
            return None, None

    def get_status(self):
        try:
            return subprocess.run(
                ["playerctl", "status"], capture_output=True, text=True, timeout=2
            ).stdout.strip()
        except Exception:
            return "Stopped"

    def refresh(self):
        self.reset_timeout()
        status = self.get_status()
        title, artist = self.get_metadata()

        if status == "Stopped" or not title:
            self.track_label.set_text("No player active")
            self.artist_label.set_text("")
            self.btn_play.set_label("󰐊")
            self.art_image.clear()
            return

        self.track_label.set_text(title or "Unknown")
        self.artist_label.set_text(artist or "")
        self.btn_play.set_label("󰐊" if status == "Paused" else "󰏤")

        art_path = self.get_art_path()
        if art_path:
            self.load_art_image(art_path)
        else:
            self.art_image.clear()

    def run_playerctl(self, cmd):
        try:
            subprocess.run(["playerctl", cmd], timeout=2)
            GLib.timeout_add(200, self.refresh)
        except Exception:
            pass

    def on_key_press(self, _, event):
        if event.keyval == Gdk.KEY_Escape:
            self.close()
        return False

    def on_timeout(self):
        self.close()
        return False

    def reset_timeout(self):
        if self.timeout_id:
            GLib.source_remove(self.timeout_id)
        self.timeout_id = GLib.timeout_add_seconds(10, self.on_timeout)

    def on_destroy(self, *args):
        if self.timeout_id:
            GLib.source_remove(self.timeout_id)
        if self.tmp_art and os.path.exists(self.tmp_art):
            os.unlink(self.tmp_art)
        Gtk.main_quit()

if __name__ == "__main__":
    win = MusicPanel()
    win.show_and_position()
    Gtk.main()
