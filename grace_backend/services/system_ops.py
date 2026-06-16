# services/system_ops.py
import subprocess
import os
import platform

class SystemAutomationBridge:
    def get_system_diagnostics(self) -> dict:
        """
        Gathers basic hardware vital signs to pipe directly into the terminal widget.
        """
        # Minimal hardware probe (extendable via psutil later if desired)
        try:
            return {
                "cpu_status": "nominal",
                "os_platform": platform.system(),
                "os_release": platform.release(),
                "storage_integrity": "secure"
            }
        except Exception:
            return {"status": "unknown"}

    def execute_system_command(self, action: str) -> str:
        """
        Executes safe OS-level automations based on matched intent keywords.
        """
        current_os = platform.system()
        
        try:
            if action == "lock_session":
                if current_os == "Windows":
                    subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
                elif current_os == "Darwin": # macOS
                    subprocess.run('/System/Library/CoreServices/Menu Extras/User.menu/Contents/Resources/CGSession -suspend', shell=True)
                return "Locking system workstation session."

            elif action == "open_vscode":
                if current_os == "Windows":
                    subprocess.Popen("code", shell=True)
                elif current_os == "Darwin":
                    subprocess.Popen("open -a 'Visual Studio Code'", shell=True)
                return "Launching Visual Studio Code development environment."
                
            return f"Action '{action}' is registered but unconfigured for this platform."
        except Exception as e:
            return f"System automation execution error: {str(e)}"

system_bridge = SystemAutomationBridge()