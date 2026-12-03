@'
>> with open("main.py", "r", encoding="utf-8") as f:
>>     code = f.read()
>>
>> old_top = "import os\nimport subprocess"
>> new_top = """import os
>> import subprocess
>> import sys
>>
>> def resource_path(relative_path):
>>     if hasattr(sys, "_MEIPASS"):
>>         return os.path.join(sys._MEIPASS, relative_path)
>>     return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)"""
>>
>> old_paths = """        base_dir = os.path.dirname(os.path.abspath(__file__))
>>         self.adb_path = os.path.join(base_dir, "platform-tools", "adb.exe")
>>         self.fastboot_path = os.path.join(
>>             base_dir, "platform-tools", "fastboot.exe"
>>         )"""
>> new_paths = """        self.adb_path = resource_path(os.path.join("platform-tools", "adb.exe"))
>>         self.fastboot_path = resource_path(os.path.join("platform-tools", "fastboot.exe"))"""
>>
>> old_geo = """        self.title("Android Multi Tool v2.0")
>>         self.geometry("960x660")"""
>> new_geo = """        self.title("Android Multi Tool v2.1")
>>         self.geometry("1060x660")"""
>>
>> old_cols = "self.tab_general.grid_columnconfigure((0, 1, 2), weight=1)"
>> new_cols = "self.tab_general.grid_columnconfigure((0, 1, 2, 3), weight=1)"
>>
>> old_fb_end = """        ctk.CTkButton(
>>             f3,
>>             text="Reboot Fastbootd (Userspace)",
>>             fg_color="#2b5b84",
>>             command=lambda: self.run_cmd(
>>                 self.fastboot_path, ["reboot", "fastboot"]
>>             ),
>>         ).pack(padx=15, pady=6, fill="x")"""
>>
>> new_fb_end = old_fb_end + """
>>
>>         # Col 3: Data & Wipe Operations (Fastboot)
>>         f4 = ctk.CTkFrame(self.tab_general)
>>         f4.grid(row=0, column=3, sticky="nsew", padx=8, pady=8)
>>         ctk.CTkLabel(
>>             f4, text="DATA & WIPE (FASTBOOT)", font=ctk.CTkFont(weight="bold")
>>         ).pack(pady=10)
>>         ctk.CTkButton(
>>             f4,
>>             text="Wipe Cache Partition",
>>             fg_color="#d35400",
>>             hover_color="#e67e22",
>>             command=lambda: self._confirm_wipe("cache"),
>>         ).pack(padx=15, pady=6, fill="x")
>>         ctk.CTkButton(
>>             f4,
>>             text="Factory Reset (Wipe Data)",
>>             fg_color="#c0392b",
>>             hover_color="#e74c3c",
>>             command=lambda: self._confirm_wipe("userdata"),
>>         ).pack(padx=15, pady=6, fill="x")
>>
>>     def _confirm_wipe(self, target):
>>         if target == "cache":
>>             if messagebox.askyesno(
>>                 "Confirm Cache Wipe",
>>                 "Erase the cache partition via Fastboot?\\n(Device must be in Fastboot mode with an unlocked bootloader.)",
>>             ):
>>                 self.run_cmd(self.fastboot_path, ["erase", "cache"])
>>         elif target == "userdata":
>>             if messagebox.askyesno(
>>                 "WARNING: Factory Reset",
>>                 "This will permanently erase ALL user data, apps, and settings on the device.\\n\\nAre you sure you want to continue?",
>>             ):
>>                 self.run_cmd(self.fastboot_path, ["-w"])"""
>>
>> old_tout = """t_out = 300 if any(k in args for k in ("flash", "sideload", "install")) else 20"""
>> new_tout = """t_out = 300 if any(k in args for k in ("flash", "sideload", "install", "-w")) else 20"""
>>
>> for old, new in [(old_top, new_top), (old_paths, new_paths), (old_geo, new_geo), (old_cols, new_cols), (old_fb_end, new_fb_end), (old_tout, new_tout)]:
>>     assert old in code, f"Could not find block: {old[:30]}"
>>     code = code.replace(old, new, 1)
>>
>> with open("main.py", "w", encoding="utf-8") as f:
>>     f.write(code)
>> print("Successfully updated main.py to v2.1!")
>> '@ | python; python main.py