import subprocess
import winreg
import ctypes
import subprocess

class GPOAudit:
    @staticmethod
    def  is_admin():
        return ctypes.windll.shell32.IsUserAnAdmin()

    @staticmethod
    def add_file_audit(folder_path):
        ps_script = f"""
        $acl = Get-Acl "{folder_path}"
        $rule = New-Object System.Security.AccessControl.FileSystemAuditRule("Everyone","Read,Write,Delete","Success,Failure")
        $acl.SetAuditRule($rule)
        Set-Acl "{folder_path}" $acl
        """
        subprocess.run(["powershell.exe", "-Command", ps_script], capture_output=True)
        print(f"✅ Audit rules set on: {folder_path}")

    @staticmethod
    def enable_all_audit_subcategories():
        print("🔧 Enabling full audit policy via AuditPol...")
        categories = [
            "Account Logon",
            "Account Management",
            "Detailed Tracking",
            "DS Access",
            "Logon/Logoff",
            "Object Access",
            "Policy Change",
            "Privilege Use",
            "Process Tracking",
            "System",
            "Authentication Policy Change",
            "Credential Validation"
        ]
        for cat in categories:
            subprocess.run([
                "powershell.exe",
                "-Command",
                f"AuditPol /set /subcategory:'{cat}' /success:enable /failure:enable"
            ], capture_output=True)
        print("✅ Audit policy categories enabled.")

    @staticmethod
    def enable_object_access_auditing():
        subprocess.run([
            "powershell.exe",
            "-Command",
            "AuditPol /set /subcategory:'Object Access' /success:enable /failure:enable"
        ], capture_output=True)
        print("✅ Audit Object Access enabled.")

    @staticmethod
    def enable_commandline_tracking():
        print("🔧 Enabling command-line auditing in Event 4688...")
        key_path = r"SYSTEM\CurrentControlSet\Control\Lsa"
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, "AuditProcessCreationIncludeCmdLine_Enabled", 0, winreg.REG_DWORD, 1)
            print("✅ Command-line auditing enabled.")
        except Exception as e:
            print(f"❌ Failed to set command-line auditing: {e}")

    @staticmethod
    def enable_powershell_logging():
        print("🔧 Enabling PowerShell module + transcript logging...")
        ps_key = r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\ModuleLogging"
        shell_key = r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
        trans_key = r"SOFTWARE\Policies\Microsoft\Windows\PowerShell\Transcription"

        try:
            for path, name, value in [
                (ps_key, "EnableModuleLogging", 1),
                (shell_key, "EnableScriptBlockLogging", 1),
                (trans_key, "EnableTranscripting", 1),
                (trans_key, "OutputDirectory", r"C:\Transcripts"),
            ]:
                with winreg.CreateKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
                    winreg.SetValueEx(key, name, 0, winreg.REG_DWORD if "Directory" not in name else winreg.REG_SZ, value)
            print("✅ PowerShell logging enabled.")
        except Exception as e:
            print(f"❌ Failed to enable PowerShell logging: {e}")
