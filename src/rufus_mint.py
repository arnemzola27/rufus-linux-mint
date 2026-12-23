#!/usr/bin/env python3
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GLib, GdkPixbuf
import subprocess, json, os, threading, tempfile

APP_TITLE = "Rufus 4.16.2445 (Linux Mint Edition)"
ICON_PATH = os.path.expanduser("~/.local/share/rufus-linux/rufus.png")

class RufusMintWindow(Gtk.Window):
    def __init__(self):
        super().__init__(title=APP_TITLE)
        self.set_default_size(430, 560)
        self.set_resizable(False)
        self.set_border_width(14)
        self.set_position(Gtk.WindowPosition.CENTER)
        if os.path.exists(ICON_PATH):
            self.set_icon_from_file(ICON_PATH)

        self.iso_path = None
        self.drives = []
        self.flashing = False

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(vbox)

        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        if os.path.exists(ICON_PATH):
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(ICON_PATH, 42, 42, True)
            header.pack_start(Gtk.Image.new_from_pixbuf(pb), False, False, 0)
        title_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        lbl_t = Gtk.Label(xalign=0)
        lbl_t.set_markup("<b><big>Rufus 4.16.2445</big></b>")
        lbl_s = Gtk.Label(label="Native Linux Mint USB Boot Creator", xalign=0)
        title_box.pack_start(lbl_t, False, False, 0)
        title_box.pack_start(lbl_s, False, False, 0)
        header.pack_start(title_box, True, True, 0)
        vbox.pack_start(header, False, False, 4)

        vbox.pack_start(self._section_label("Drive Properties"), False, False, 0)
        vbox.pack_start(Gtk.Label(label="Device", xalign=0), False, False, 0)
        dev_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.combo_dev = Gtk.ComboBoxText()
        dev_row.pack_start(self.combo_dev, True, True, 0)
        btn_refresh = Gtk.Button(label="↻")
        btn_refresh.connect("clicked", lambda _: self.refresh_drives())
        dev_row.pack_start(btn_refresh, False, False, 0)
        vbox.pack_start(dev_row, False, False, 0)

        vbox.pack_start(Gtk.Label(label="Boot selection", xalign=0), False, False, 0)
        iso_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        self.entry_iso = Gtk.Entry()
        self.entry_iso.set_placeholder_text("Disk or ISO image (Please select)")
        self.entry_iso.set_editable(False)
        iso_row.pack_start(self.entry_iso, True, True, 0)
        btn_select = Gtk.Button(label="SELECT")
        btn_select.connect("clicked", self.on_select_iso)
        iso_row.pack_start(btn_select, False, False, 0)
        vbox.pack_start(iso_row, False, False, 0)
        grid_part = Gtk.Grid(column_spacing=10, row_spacing=4, column_homogeneous=True)
        grid_part.attach(Gtk.Label(label="Partition scheme", xalign=0), 0, 0, 1, 1)
        grid_part.attach(Gtk.Label(label="Target system", xalign=0), 1, 0, 1, 1)

        self.combo_part = Gtk.ComboBoxText()
        self.combo_part.append("gpt", "GPT")
        self.combo_part.append("msdos", "MBR")
        self.combo_part.set_active(0)
        self.combo_part.connect("changed", self.on_part_changed)
        grid_part.attach(self.combo_part, 0, 1, 1, 1)

        self.combo_target = Gtk.ComboBoxText()
        self.combo_target.append("uefi", "UEFI (non CSM)")
        self.combo_target.set_active(0)
        grid_part.attach(self.combo_target, 1, 1, 1, 1)
        vbox.pack_start(grid_part, False, False, 2)

        vbox.pack_start(self._section_label("Format Options"), False, False, 4)
        vbox.pack_start(Gtk.Label(label="Volume label", xalign=0), False, False, 0)
        self.entry_label = Gtk.Entry()
        self.entry_label.set_text("RUFUS_USB")
        vbox.pack_start(self.entry_label, False, False, 0)

        grid_fmt = Gtk.Grid(column_spacing=10, row_spacing=4, column_homogeneous=True)
        grid_fmt.attach(Gtk.Label(label="File system", xalign=0), 0, 0, 1, 1)
        grid_fmt.attach(Gtk.Label(label="Write mode", xalign=0), 1, 0, 1, 1)

        self.combo_fs = Gtk.ComboBoxText()
        self.combo_fs.append("fat32", "FAT32 (Default)")
        self.combo_fs.append("ntfs", "NTFS")
        self.combo_fs.append("ext4", "ext4")
        self.combo_fs.set_active(0)
        grid_fmt.attach(self.combo_fs, 0, 1, 1, 1)

        self.combo_mode = Gtk.ComboBoxText()
        self.combo_mode.append("auto", "Auto (Linux DD / Win ISO)")
        self.combo_mode.append("dd", "DD Image mode")
        self.combo_mode.set_active(0)
        grid_fmt.attach(self.combo_mode, 1, 1, 1, 1)
        vbox.pack_start(grid_fmt, False, False, 2)

        vbox.pack_start(self._section_label("Status"), False, False, 4)
        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)
        self.progress.set_text("READY")
        vbox.pack_start(self.progress, False, False, 0)

        btn_row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.btn_log = Gtk.Button(label="Log")
        self.btn_log.connect("clicked", self.on_show_log)
        btn_row.pack_start(self.btn_log, False, False, 0)

        self.btn_start = Gtk.Button(label="START")
        self.btn_start.get_style_context().add_class("suggested-action")
        self.btn_start.connect("clicked", self.on_start)
        btn_row.pack_end(self.btn_start, False, False, 0)

        btn_close = Gtk.Button(label="CLOSE")
        btn_close.connect("clicked", lambda _: Gtk.main_quit())
        btn_row.pack_end(btn_close, False, False, 0)
        vbox.pack_end(btn_row, False, False, 0)

        self.log_lines = ["Rufus 4.16.2445 Linux Mint backend initialized."]
        self.refresh_drives()

    def _section_label(self, text):
        lbl = Gtk.Label(xalign=0)
        lbl.set_markup(f"<b>{text}</b>")
        return lbl

    def log(self, msg):
        self.log_lines.append(msg)
        GLib.idle_add(self.progress.set_text, msg[:55])

    def on_part_changed(self, combo):
        self.combo_target.remove_all()
        if combo.get_active_id() == "gpt":
            self.combo_target.append("uefi", "UEFI (non CSM)")
        else:
            self.combo_target.append("bios", "BIOS or UEFI")
        self.combo_target.set_active(0)

    def refresh_drives(self):
        self.combo_dev.remove_all()
        self.drives = []
        try:
            out = subprocess.check_output(["lsblk", "-J", "-o", "NAME,SIZE,MODEL,TRAN,RM,TYPE"], text=True)
            data = json.loads(out)
            for dev in data.get("blockdevices", []):
                if dev.get("type") == "disk" and (dev.get("tran") == "usb" or dev.get("rm") in (True, "1", 1)):
                    path = f"/dev/{dev['name']}"
                    model = (dev.get("model") or "USB Drive").strip()
                    size = dev.get("size", "")
                    label = f"{model} ({path}) [{size}]"
                    self.drives.append((path, label))
                    self.combo_dev.append(path, label)
            if self.drives:
                self.combo_dev.set_active(0)
            else:
                self.combo_dev.append("none", "No USB flash drive detected")
                self.combo_dev.set_active(0)
        except Exception as e:
            self.log(f"Drive scan error: {e}")

    def on_select_iso(self, _):
        dlg = Gtk.FileChooserDialog(title="Select ISO Image", parent=self, action=Gtk.FileChooserAction.OPEN)
        dlg.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        filt = Gtk.FileFilter()
        filt.set_name("ISO Images (*.iso, *.img)")
        filt.add_pattern("*.iso")
        filt.add_pattern("*.ISO")
        filt.add_pattern("*.img")
        dlg.add_filter(filt)
        if dlg.run() == Gtk.ResponseType.OK:
            self.iso_path = dlg.get_filename()
            base = os.path.basename(self.iso_path)
            self.entry_iso.set_text(base)
            clean_lbl = os.path.splitext(base)[0].upper().replace(" ", "_")[:11]
            self.entry_label.set_text(clean_lbl or "RUFUS_USB")
            self.log(f"Selected: {base}")
        dlg.destroy()

    def on_show_log(self, _):
        dlg = Gtk.MessageDialog(transient_for=self, flags=0, message_type=Gtk.MessageType.INFO,
                                buttons=Gtk.ButtonsType.OK, text="Rufus Log")
        dlg.format_secondary_text("\n".join(self.log_lines[-25:]))
        dlg.run()
        dlg.destroy()

    def _alert(self, msg):
        dlg = Gtk.MessageDialog(transient_for=self, flags=0, message_type=Gtk.MessageType.ERROR,
                                buttons=Gtk.ButtonsType.OK, text=msg)
        dlg.run()
        dlg.destroy()

    def on_start(self, _):
        if self.flashing:
            return
        dev = self.combo_dev.get_active_id()
        if not dev or dev == "none":
            return self._alert("No USB device selected.")
        if not self.iso_path or not os.path.exists(self.iso_path):
            return self._alert("Please select a valid ISO file first.")

        dlg = Gtk.MessageDialog(transient_for=self, flags=0, message_type=Gtk.MessageType.WARNING,
                                buttons=Gtk.ButtonsType.OK_CANCEL,
                                text=f"WARNING: ALL DATA ON {dev} WILL BE DESTROYED!")
        dlg.format_secondary_text(f"Target: {self.combo_dev.get_active_text()}\nISO: {os.path.basename(self.iso_path)}")
        res = dlg.run()
        dlg.destroy()
        if res != Gtk.ResponseType.OK:
            return

        self.flashing = True
        self.btn_start.set_sensitive(False)
        threading.Thread(target=self._flash_worker, args=(dev,), daemon=True).start()

    def _flash_worker(self, dev):
        part, fs, mode = self.combo_part.get_active_id(), self.combo_fs.get_active_id(), self.combo_mode.get_active_id()
        lbl = self.entry_label.get_text().strip() or "RUFUS_USB"
        script = f"""#!/bin/bash
set -e
DEV="{dev}"; ISO="{self.iso_path}"; PART_SCHEME="{part}"; FS_TYPE="{fs}"; LABEL="{lbl}"; MODE="{mode}"
for p in $(lsblk -ln -o NAME "$DEV" | tail -n +2); do umount -f "/dev/$p" 2>/dev/null || true; done
IS_WIN=0
[ "$MODE" = "auto" ] && 7z l "$ISO" | grep -qi "sources/install\\.wim\\|sources/install\\.esd" && IS_WIN=1
if [ "$IS_WIN" -eq 0 ]; then
    echo "Writing hybrid ISO in DD mode..."
    dd if="$ISO" of="$DEV" bs=4M conv=fsync status=none && sync && echo "DONE" && exit 0
fi
echo "Windows ISO detected! Partitioning ($PART_SCHEME)..."
wipefs -a "$DEV" && parted -s "$DEV" mklabel "$PART_SCHEME" && parted -s "$DEV" mkpart primary 1MiB 100%
[ "$PART_SCHEME" = "msdos" ] && parted -s "$DEV" set 1 boot on
partprobe "$DEV" && sleep 2
P="${{DEV}}1"
if [ "$FS_TYPE" = "ntfs" ]; then mkfs.ntfs -f -L "$LABEL" "$P"
elif [ "$FS_TYPE" = "ext4" ]; then mkfs.ext4 -F -L "$LABEL" "$P"
else mkfs.fat -F 32 -n "${{LABEL:0:11}}" "$P"; fi
MNT=$(mktemp -d) && mount "$P" "$MNT"
echo "Extracting Windows ISO files..."
if [ "$FS_TYPE" = "fat32" ] && 7z l "$ISO" | grep -qi "sources/install\\.wim"; then
    7z x "$ISO" -o"$MNT" -xr!sources/install.wim -y >/dev/null && mkdir -p "$MNT/sources"
    TMP_WIM=$(mktemp -u).wim && 7z e "$ISO" sources/install.wim -o"$(dirname "$TMP_WIM")" -y >/dev/null
    mv "$(dirname "$TMP_WIM")/install.wim" "$TMP_WIM"
    echo "Splitting install.wim for FAT32..."
    wimlib-imagex split "$TMP_WIM" "$MNT/sources/install.swm" 3800 && rm -f "$TMP_WIM"
else 7z x "$ISO" -o"$MNT" -y >/dev/null; fi
sync && umount "$MNT" && rmdir "$MNT" && echo "DONE"
"""
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".sh", mode="w")
        tmp.write(script); tmp.close(); os.chmod(tmp.name, 0o755)
        GLib.idle_add(GLib.timeout_add, 120, lambda: (self.progress.pulse(), self.flashing)[1])
        try:
            proc = subprocess.Popen(["pkexec", "bash", tmp.name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in proc.stdout:
                if line.strip(): self.log(line.strip())
            proc.wait()
            GLib.idle_add(self.progress.set_fraction, 1.0 if proc.returncode == 0 else 0.0)
            self.log("READY - Bootable USB created!" if proc.returncode == 0 else f"Failed (code {proc.returncode})")
        finally:
            os.unlink(tmp.name); self.flashing = False; GLib.idle_add(self.btn_start.set_sensitive, True)

if __name__ == "__main__":
    win = RufusMintWindow()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()
