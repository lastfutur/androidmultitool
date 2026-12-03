import os
import subprocess
import sys

def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)
import threading
import time
from tkinter import filedialog, messagebox
import customtkinter as ctk
import serial.tools.list_ports

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AndroidMultiTool(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Android Multi Tool v2.1")
        self.geometry("1060x660")
        self.resizable(False, False)

        self.adb_path = resource_path(os.path.join("platform-tools", "adb.exe"))
        self.fastboot_path = resource_path(os.path.join("platform-tools", "fastboot.exe"))

        self.monitoring = True
        self.all_packages = []
        self.selected_img_path = ""
        self.selected_zip_path = ""

        self._build_ui()
        self._start_device_monitor()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- TOP STATUS BAR ---
        self.status_card = ctk.CTkFrame(self, height=55)
        self.status_card.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))

        self.status_indicator = ctk.CTkLabel(
            self.status_card,
            text="● Waiting for device...",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#f39c12",
        )
        self.status_indicator.pack(side="left", padx=15, pady=12)

        ctk.CTkButton(
            self.status_card,
            text="Clear Log",
            width=90,
            fg_color="#444444",
            hover_color="#555555",
            command=self.clear_log,
        ).pack(side="right", padx=15, pady=12)

        # --- TABBED WORKSPACE ---
        self.tabview = ctk.CTkTabview(self, height=340)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)

        self.tab_general = self.tabview.add("General & Reboot")
        self.tab_apps = self.tabview.add("App Manager")
        self.tab_flash = self.tabview.add("Partition Flasher")
        self.tab_ports = self.tabview.add("COM / Chipset Scanner")

        self._build_general_tab()
        self._build_apps_tab()
        self._build_flash_tab()
        self._build_ports_tab()

        # --- BOTTOM CONSOLE LOG ---
        log_frame = ctk.CTkFrame(self, fg_color="transparent")
        log_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 15))
        log_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            log_frame,
            text="OPERATION LOG",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="gray",
        ).grid(row=0, column=0, sticky="w", pady=(0, 3))

        self.console = ctk.CTkTextbox(
            log_frame,
            height=175,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word",
        )
        self.console.grid(row=1, column=0, sticky="ew")
        self.log("Android Multi Tool v2.0 initialized.")

    # =========================================================================
    # TAB 1: GENERAL & REBOOT
    # =========================================================================
    def _build_general_tab(self):
        self.tab_general.grid_columnconfigure((0, 1, 2, 3), weight=1)

        # Col 0: ADB Diagnostics
        f1 = ctk.CTkFrame(self.tab_general)
        f1.grid(row=0, column=0, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            f1, text="ADB DIAGNOSTICS", font=ctk.CTkFont(weight="bold")
        ).pack(pady=10)
        ctk.CTkButton(
            f1, text="Read Device Info", command=self.read_device_info
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f1, text="Install APK File", command=self.install_apk
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f1,
            text="Check Battery Stats",
            command=lambda: self.run_cmd(
                self.adb_path, ["shell", "dumpsys", "battery"]
            ),
        ).pack(padx=15, pady=6, fill="x")

        # Col 1: Reboot Manager
        f2 = ctk.CTkFrame(self.tab_general)
        f2.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            f2, text="REBOOT MANAGER", font=ctk.CTkFont(weight="bold")
        ).pack(pady=10)
        ctk.CTkButton(
            f2,
            text="Reboot System",
            command=lambda: self.run_cmd(self.adb_path, ["reboot"]),
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f2,
            text="Reboot Recovery",
            command=lambda: self.run_cmd(self.adb_path, ["reboot", "recovery"]),
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f2,
            text="Reboot Bootloader",
            command=lambda: self.run_cmd(
                self.adb_path, ["reboot", "bootloader"]
            ),
        ).pack(padx=15, pady=6, fill="x")

        # Col 2: Fastboot Quick Actions
        f3 = ctk.CTkFrame(self.tab_general)
        f3.grid(row=0, column=2, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            f3, text="FASTBOOT ACTIONS", font=ctk.CTkFont(weight="bold")
        ).pack(pady=10)
        ctk.CTkButton(
            f3,
            text="GetVar All (Device Info)",
            fg_color="#2b5b84",
            command=lambda: self.run_cmd(
                self.fastboot_path, ["getvar", "all"]
            ),
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f3,
            text="Fastboot Reboot",
            fg_color="#2b5b84",
            command=lambda: self.run_cmd(self.fastboot_path, ["reboot"]),
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f3,
            text="Reboot Fastbootd (Userspace)",
            fg_color="#2b5b84",
            command=lambda: self.run_cmd(
                self.fastboot_path, ["reboot", "fastboot"]
            ),
        ).pack(padx=15, pady=6, fill="x")

        # Col 3: Data & Wipe Operations (Fastboot)
        f4 = ctk.CTkFrame(self.tab_general)
        f4.grid(row=0, column=3, sticky="nsew", padx=8, pady=8)
        ctk.CTkLabel(
            f4, text="DATA & WIPE (FASTBOOT)", font=ctk.CTkFont(weight="bold")
        ).pack(pady=10)
        ctk.CTkButton(
            f4,
            text="Wipe Cache Partition",
            fg_color="#d35400",
            hover_color="#e67e22",
            command=lambda: self._confirm_wipe("cache"),
        ).pack(padx=15, pady=6, fill="x")
        ctk.CTkButton(
            f4,
            text="Factory Reset (Wipe Data)",
            fg_color="#c0392b",
            hover_color="#e74c3c",
            command=lambda: self._confirm_wipe("userdata"),
        ).pack(padx=15, pady=6, fill="x")

    def _confirm_wipe(self, target):
        if target == "cache":
            if messagebox.askyesno(
                "Confirm Cache Wipe",
                "Erase the cache partition via Fastboot?\n(Device must be in Fastboot mode with an unlocked bootloader.)",
            ):
                self.run_cmd(self.fastboot_path, ["erase", "cache"])
        elif target == "userdata":
            if messagebox.askyesno(
                "WARNING: Factory Reset",
                "This will permanently erase ALL user data, apps, and settings on the device.\n\nAre you sure you want to continue?",
            ):
                self.run_cmd(self.fastboot_path, ["-w"])

    # =========================================================================
    # TAB 2: APP MANAGER / DEBLOATER
    # =========================================================================
    def _build_apps_tab(self):
        self.tab_apps.grid_columnconfigure(0, weight=1)
        self.tab_apps.grid_rowconfigure(1, weight=1)

        top_controls = ctk.CTkFrame(self.tab_apps, fg_color="transparent")
        top_controls.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

        self.pkg_filter = ctk.CTkOptionMenu(
            top_controls, values=["All Packages", "Third-Party Only (-3)", "System Only (-s)"]
        )
        self.pkg_filter.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            top_controls, text="Load Packages", width=130, command=self.load_packages
        ).pack(side="left", padx=(0, 8))

        self.search_entry = ctk.CTkEntry(
            top_controls, placeholder_text="Search package name (e.g. facebook, miui)..."
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<KeyRelease>", lambda e: self._filter_package_list())

        self.pkg_listbox = ctk.CTkTextbox(
            self.tab_apps, font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.pkg_listbox.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)

        action_bar = ctk.CTkFrame(self.tab_apps, fg_color="transparent")
        action_bar.grid(row=2, column=0, sticky="ew", padx=5, pady=5)

        self.target_pkg_entry = ctk.CTkEntry(
            action_bar, placeholder_text="Paste exact package name to manage (e.g. com.android.chrome)"
        )
        self.target_pkg_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        ctk.CTkButton(
            action_bar,
            text="Disable",
            width=90,
            fg_color="#d35400",
            hover_color="#e67e22",
            command=lambda: self._manage_package("disable"),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            action_bar,
            text="Enable",
            width=90,
            fg_color="#27ae60",
            hover_color="#2ecc71",
            command=lambda: self._manage_package("enable"),
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            action_bar,
            text="Uninstall (User 0)",
            width=130,
            fg_color="#c0392b",
            hover_color="#e74c3c",
            command=lambda: self._manage_package("uninstall"),
        ).pack(side="left", padx=(4, 0))

    def load_packages(self):
        mode = self.pkg_filter.get()
        args = ["shell", "pm", "list", "packages"]
        if "Third-Party" in mode:
            args.append("-3")
        elif "System" in mode:
            args.append("-s")

        def worker():
            self.log("Fetching installed packages...")
            out, err = self._execute_silent(self.adb_path, args)
            if out:
                self.all_packages = sorted(
                    [line.replace("package:", "").strip() for line in out.splitlines() if line.strip()]
                )
                self.log(f"Loaded {len(self.all_packages)} packages.")
                self.after(0, self._filter_package_list)
            elif err:
                self.log(f"[ERR] {err}")

        threading.Thread(target=worker, daemon=True).start()

    def _filter_package_list(self):
        query = self.search_entry.get().strip().lower()
        filtered = [p for p in self.all_packages if query in p.lower()]
        self.pkg_listbox.delete("1.0", "end")
        self.pkg_listbox.insert("1.0", "\n".join(filtered))

    def _manage_package(self, action):
        pkg = self.target_pkg_entry.get().strip()
        if not pkg:
            self.log("Enter or paste a package name first.")
            return
        if action == "disable":
            self.run_cmd(self.adb_path, ["shell", "pm", "disable-user", "--user", "0", pkg])
        elif action == "enable":
            self.run_cmd(self.adb_path, ["shell", "pm", "enable", pkg])
        elif action == "uninstall":
            if messagebox.askyesno("Confirm Uninstall", f"Uninstall {pkg} for User 0?"):
                self.run_cmd(self.adb_path, ["shell", "pm", "uninstall", "-k", "--user", "0", pkg])

    # =========================================================================
    # TAB 3: PARTITION FLASHER & SIDELOAD
    # =========================================================================
    def _build_flash_tab(self):
        self.tab_flash.grid_columnconfigure(0, weight=1)

        # Fastboot Image Flasher Card
        fb_card = ctk.CTkFrame(self.tab_flash)
        fb_card.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        fb_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            fb_card, text="FASTBOOT PARTITION FLASHER (.IMG)", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=15, pady=(10, 5))

        ctk.CTkLabel(fb_card, text="Target Partition:").grid(row=1, column=0, padx=15, pady=8, sticky="w")
        self.partition_menu = ctk.CTkOptionMenu(
            fb_card, values=["boot", "init_boot", "recovery", "vbmeta", "dtbo", "super", "userdata"]
        )
        self.partition_menu.grid(row=1, column=1, padx=5, pady=8, sticky="w")

        self.img_label = ctk.CTkLabel(fb_card, text="No .img file selected", text_color="gray")
        self.img_label.grid(row=2, column=0, columnspan=2, padx=15, pady=8, sticky="w")

        ctk.CTkButton(fb_card, text="Browse .IMG", width=110, command=self._select_img).grid(
            row=2, column=2, padx=15, pady=8
        )

        self.disable_verity_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            fb_card,
            text="Disable AVB Verity/Verification (for vbmeta)",
            variable=self.disable_verity_var,
        ).grid(row=3, column=0, columnspan=2, padx=15, pady=(0, 12), sticky="w")

        ctk.CTkButton(
            fb_card,
            text="Flash Partition",
            width=130,
            fg_color="#c0392b",
            hover_color="#e74c3c",
            command=self._flash_partition,
        ).grid(row=3, column=2, padx=15, pady=(0, 12))

        # ADB Sideload Card
        sl_card = ctk.CTkFrame(self.tab_flash)
        sl_card.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        sl_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            sl_card, text="ADB RECOVERY SIDELOAD (.ZIP)", font=ctk.CTkFont(weight="bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=15, pady=(10, 5))

        self.zip_label = ctk.CTkLabel(sl_card, text="No OTA/Update .zip selected", text_color="gray")
        self.zip_label.grid(row=1, column=0, padx=15, pady=10, sticky="w")

        ctk.CTkButton(sl_card, text="Browse .ZIP", width=110, command=self._select_zip).grid(
            row=1, column=1, padx=5, pady=10
        )

        ctk.CTkButton(
            sl_card,
            text="Start Sideload",
            width=130,
            fg_color="#2b5b84",
            command=self._start_sideload,
        ).grid(row=1, column=2, padx=15, pady=10)

    def _select_img(self):
        path = filedialog.askopenfilename(title="Select Partition Image", filetypes=[("Image File", "*.img")])
        if path:
            self.selected_img_path = path
            self.img_label.configure(text=os.path.basename(path), text_color="white")

    def _flash_partition(self):
        if not self.selected_img_path:
            self.log("Select an .img file first.")
            return
        part = self.partition_menu.get()
        if not messagebox.askyesno("Confirm Flash", f"Flash {os.path.basename(self.selected_img_path)} to '{part}'?"):
            return
        args = ["flash"]
        if part == "vbmeta" and self.disable_verity_var.get():
            args.extend(["--disable-verity", "--disable-verification"])
        args.extend([part, self.selected_img_path])
        self.run_cmd(self.fastboot_path, args)

    def _select_zip(self):
        path = filedialog.askopenfilename(title="Select Update ZIP", filetypes=[("ZIP Archive", "*.zip")])
        if path:
            self.selected_zip_path = path
            self.zip_label.configure(text=os.path.basename(path), text_color="white")

    def _start_sideload(self):
        if not self.selected_zip_path:
            self.log("Select a .zip package first.")
            return
        self.run_cmd(self.adb_path, ["sideload", self.selected_zip_path])

    # =========================================================================
    # TAB 4: COM PORT / CHIPSET SCANNER
    # =========================================================================
    def _build_ports_tab(self):
        self.tab_ports.grid_columnconfigure(0, weight=1)
        self.tab_ports.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self.tab_ports, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=8)

        ctk.CTkLabel(
            header,
            text="Detects Qualcomm EDL (9008), MediaTek Preloader/VCOM, Samsung Modem & Spreadtrum ports",
            text_color="gray",
        ).pack(side="left")

        ctk.CTkButton(header, text="Scan COM Ports", width=130, command=self.scan_com_ports).pack(
            side="right"
        )

        self.ports_box = ctk.CTkTextbox(
            self.tab_ports, font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.ports_box.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.ports_box.insert("1.0", "Click 'Scan COM Ports' to inspect active USB serial interfaces...")

    def scan_com_ports(self):
        ports = list(serial.tools.list_ports.comports())
        self.ports_box.delete("1.0", "end")

        if not ports:
            self.ports_box.insert("1.0", "No active COM ports detected on this PC.")
            self.log("COM scan complete: 0 ports found.")
            return

        known_vids = {
            "05C6": "Qualcomm (EDL 9008 / Diag Mode)",
            "0E8D": "MediaTek (Preloader / BROM / VCOM)",
            "04E8": "Samsung (Download / Modem Interface)",
            "1782": "Unisoc / Spreadtrum (Diag / Download)",
        }

        lines = []
        for p in sorted(ports, key=lambda x: x.device):
            vid_hex = f"{p.vid:04X}" if p.vid else "N/A"
            pid_hex = f"{p.pid:04X}" if p.pid else "N/A"
            chipset_hint = known_vids.get(vid_hex, "Standard Serial / Unknown USB Device")
            entry = (
                f"Port: {p.device} | Description: {p.description}\n"
                f"  -> VID:PID = {vid_hex}:{pid_hex} | Identified: {chipset_hint}\n"
                f"  -> Hardware ID: {p.hwid}\n"
                + "-" * 72
            )
            lines.append(entry)

        self.ports_box.insert("1.0", "\n".join(lines))
        self.log(f"COM scan complete: {len(ports)} active port(s) listed.")

    # =========================================================================
    # CORE EXECUTION & BACKGROUND MONITORING
    # =========================================================================
    def log(self, message):
        self.after(0, self._append_log, message)

    def _append_log(self, message):
        self.console.insert("end", f"> {message}\n")
        self.console.see("end")

    def clear_log(self):
        self.console.delete("1.0", "end")

    def _execute_silent(self, binary, args, timeout=20):
        if not os.path.exists(binary):
            return None, f"Missing binary: {binary}"
        try:
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            proc = subprocess.Popen(
                [binary] + args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                startupinfo=startupinfo,
            )
            out, err = proc.communicate(timeout=timeout)
            return out.strip(), err.strip()
        except Exception as e:
            return None, str(e)

    def run_cmd(self, binary, args):
        def worker():
            self.log(f"Executing: {os.path.basename(binary)} {' '.join(args)}")
            # Longer timeout for flashing or sideloading large files
            t_out = 300 if any(k in args for k in ("flash", "sideload", "install", "-w")) else 20
            out, err = self._execute_silent(binary, args, timeout=t_out)
            if out:
                self.log(out)
            if err:
                self.log(f"[INFO/ERR] {err}")

        threading.Thread(target=worker, daemon=True).start()

    def read_device_info(self):
        def worker():
            self.log("Reading device properties...")
            props = {
                "Brand": "ro.product.brand",
                "Model": "ro.product.model",
                "Android Version": "ro.build.version.release",
                "Security Patch": "ro.build.version.security_patch",
                "Hardware/Chipset": "ro.hardware",
                "Serial Number": "ro.serialno",
            }
            for label, prop in props.items():
                out, _ = self._execute_silent(self.adb_path, ["shell", "getprop", prop])
                if out:
                    self.log(f"{label}: {out}")

        threading.Thread(target=worker, daemon=True).start()

    def install_apk(self):
        apk_file = filedialog.askopenfilename(
            title="Select APK File", filetypes=[("Android Package", "*.apk")]
        )
        if apk_file:
            self.run_cmd(self.adb_path, ["install", "-r", apk_file])

    def _start_device_monitor(self):
        def poll():
            while self.monitoring:
                adb_out, _ = self._execute_silent(self.adb_path, ["devices"])
                fb_out, _ = self._execute_silent(self.fastboot_path, ["devices"])

                status_text = "● No device connected"
                color = "#e74c3c"

                if adb_out:
                    lines = [line for line in adb_out.splitlines()[1:] if line.strip()]
                    if lines and "\t" in lines[0]:
                        serial_num, state = lines[0].split("\t")
                        if state == "device":
                            status_text = f"● ADB Connected ({serial_num})"
                            color = "#2ecc71"
                        elif state == "unauthorized":
                            status_text = f"● Unauthorized — Accept RSA prompt ({serial_num})"
                            color = "#f39c12"
                        elif state == "sideload":
                            status_text = f"● ADB Sideload Mode ({serial_num})"
                            color = "#9b59b6"

                if fb_out and "fastboot" in fb_out:
                    serial_num = fb_out.split()[0]
                    status_text = f"● Fastboot Connected ({serial_num})"
                    color = "#3498db"

                self.after(0, self._update_status, status_text, color)
                time.sleep(2.5)

        threading.Thread(target=poll, daemon=True).start()

    def _update_status(self, text, color):
        self.status_indicator.configure(text=text, text_color=color)

    def on_closing(self):
        self.monitoring = False
        self.destroy()


if __name__ == "__main__":
    app = AndroidMultiTool()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()