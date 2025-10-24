import os
import getpass
import sys
import subprocess
import json
from pathlib import Path

class VenvManager:
    def __init__(self):
        self.username = getpass.getuser()
        self.winpath = f"C:/Users/{self.username}/.env"
    
    def check_status(self):
        """Check if .env folder exists, create if not"""
        env_path = self.winpath
        if os.path.exists(env_path):
            print("User .env path found ✅")
        else:
            os.makedirs(env_path, exist_ok=True)
            print("User .env folder created 🛠️")
        return env_path

    def get_venv_path(self, venv_name):
        """Get full path to a virtual environment"""
        return os.path.join(self.winpath, venv_name)

    def get_python_executable(self, venv_name):
        """Get path to Python executable in virtual environment"""
        venv_path = self.get_venv_path(venv_name)
        if sys.platform == "win32":
            return os.path.join(venv_path, "Scripts", "python.exe")
        else:
            return os.path.join(venv_path, "bin", "python")

    def get_pip_executable(self, venv_name):
        """Get path to pip executable in virtual environment"""
        venv_path = self.get_venv_path(venv_name)
        if sys.platform == "win32":
            return os.path.join(venv_path, "Scripts", "pip.exe")
        else:
            return os.path.join(venv_path, "bin", "pip")

    def venv_exists(self, venv_name):
        """Check if a virtual environment exists"""
        venv_path = self.get_venv_path(venv_name)
        pyvenv_file = os.path.join(venv_path, 'pyvenv.cfg')
        return os.path.isdir(venv_path) and os.path.isfile(pyvenv_file)

    def list_user_venvs(self):
        """List only real virtual environments in .env"""
        env_path = self.winpath
        print("\nDetected user virtual environments:")
        found = False
        venvs = []
        
        if os.path.exists(env_path):
            for item in os.listdir(env_path):
                item_path = os.path.join(env_path, item)
                pyvenv_file = os.path.join(item_path, 'pyvenv.cfg')
                if os.path.isdir(item_path) and os.path.isfile(pyvenv_file):
                    print(f"🔹 {item}")
                    venvs.append(item)
                    found = True
        
        if not found:
            print("No user virtual environments found.")
        
        return venvs

    def list_global_venvs(self):
        """List global virtual environments (only real ones)"""
        print("\nDetected global Python virtual environments:")
        base_paths = [sys.prefix, sys.exec_prefix, sys.base_prefix]
        found = False
        for path in set(base_paths):
            if os.path.exists(path):
                pyvenv_file = os.path.join(path, 'pyvenv.cfg')
                if os.path.isfile(pyvenv_file):
                    name = os.path.basename(path)
                    print(f"🔹 {name} ({path})")
                    found = True
        if not found:
            print("No global virtual environments found.")

    def create_venv(self, venv_name, python_version="3.12"):
        """Create a new virtual environment"""
        venv_path = self.get_venv_path(venv_name)
        
        if self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' already exists!")
            return False
        
        try:
            # Use the system's Python to create venv
            subprocess.run([sys.executable, "-m", "venv", venv_path], check=True)
            print(f"✅ Virtual environment '{venv_name}' created successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create virtual environment: {e}")
            return False

    def list_packages(self, venv_name, format_output="table"):
        """List installed packages in a virtual environment"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return None
        
        python_exec = self.get_python_executable(venv_name)
        
        try:
            if format_output == "json":
                # Get packages as JSON
                result = subprocess.run(
                    [python_exec, "-m", "pip", "list", "--format=json"],
                    capture_output=True, text=True, check=True
                )
                packages = json.loads(result.stdout)
                return packages
            else:
                # Get packages as table (default pip list output)
                result = subprocess.run(
                    [python_exec, "-m", "pip", "list"],
                    capture_output=True, text=True, check=True
                )
                print(f"\n📦 Packages in '{venv_name}':")
                print(result.stdout)
                return result.stdout
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to list packages: {e}")
            return None

    def install_package(self, venv_name, package_name, version=None):
        """Install a package in a virtual environment"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return False
        
        pip_exec = self.get_pip_executable(venv_name)
        package_spec = f"{package_name}=={version}" if version else package_name
        
        try:
            print(f"📥 Installing {package_spec} in '{venv_name}'...")
            subprocess.run([pip_exec, "install", package_spec], check=True)
            print(f"✅ Package '{package_spec}' installed successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install package: {e}")
            return False

    def uninstall_package(self, venv_name, package_name):
        """Uninstall a package from a virtual environment"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return False
        
        pip_exec = self.get_pip_executable(venv_name)
        
        try:
            print(f"🗑️ Uninstalling {package_name} from '{venv_name}'...")
            subprocess.run([pip_exec, "uninstall", "-y", package_name], check=True)
            print(f"✅ Package '{package_name}' uninstalled successfully!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to uninstall package: {e}")
            return False

    def export_requirements(self, venv_name, output_file=None):
        """Export requirements to a file"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return False
        
        pip_exec = self.get_pip_executable(venv_name)
        
        if not output_file:
            output_file = f"requirements_{venv_name}.txt"
        
        try:
            print(f"📄 Exporting requirements for '{venv_name}' to {output_file}...")
            with open(output_file, 'w') as f:
                subprocess.run([pip_exec, "freeze"], stdout=f, check=True)
            print(f"✅ Requirements exported to {output_file}!")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to export requirements: {e}")
            return False

    def run_script(self, venv_name, script_path, *script_args):
        """Run a Python script in a virtual environment"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return False
        
        python_exec = self.get_python_executable(venv_name)
        
        if not os.path.exists(script_path):
            print(f"Script '{script_path}' not found!")
            return False
        
        try:
            print(f"🚀 Running script in '{venv_name}': {script_path}")
            result = subprocess.run(
                [python_exec, script_path] + list(script_args),
                check=True
            )
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Script execution failed: {e}")
            return False

    def get_venv_info(self, venv_name):
        """Get information about a virtual environment"""
        if not self.venv_exists(venv_name):
            print(f"Virtual environment '{venv_name}' not found!")
            return None
        
        venv_path = self.get_venv_path(venv_name)
        python_exec = self.get_python_executable(venv_name)
        
        try:
            # Get Python version
            version_result = subprocess.run(
                [python_exec, "--version"],
                capture_output=True, text=True, check=True
            )
            
            # Get number of packages
            packages_result = subprocess.run(
                [python_exec, "-m", "pip", "list", "--format=json"],
                capture_output=True, text=True, check=True
            )
            packages = json.loads(packages_result.stdout)
            
            info = {
                "name": venv_name,
                "path": venv_path,
                "python_version": version_result.stdout.strip(),
                "package_count": len(packages),
                "packages": packages
            }
            
            return info
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to get environment info: {e}")
            return None


def main():
    manager = VenvManager()
    env_path = manager.check_status()
    
    while True:
        print("\n" + "="*50)
        print("🐍 Virtual Environment Manager")
        print("="*50)
        print("1. List virtual environments")
        print("2. Create new virtual environment")
        print("3. List packages in environment")
        print("4. Install package")
        print("5. Uninstall package")
        print("6. Export requirements")
        print("7. Run script in environment")
        print("8. Get environment info")
        print("9. Exit")
        
        choice = input("\nEnter your choice (1-9): ").strip()
        
        if choice == "1":
            manager.list_user_venvs()
            manager.list_global_venvs()
        
        elif choice == "2":
            venv_name = input("Enter virtual environment name: ").strip()
            manager.create_venv(venv_name)
        
        elif choice == "3":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                manager.list_packages(venv_name)
        
        elif choice == "4":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                package = input("Enter package name: ").strip()
                version = input("Enter version (optional, press enter to skip): ").strip()
                version = version if version else None
                manager.install_package(venv_name, package, version)
        
        elif choice == "5":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                package = input("Enter package name to uninstall: ").strip()
                manager.uninstall_package(venv_name, package)
        
        elif choice == "6":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                output_file = input("Enter output file (optional, press enter for default): ").strip()
                output_file = output_file if output_file else None
                manager.export_requirements(venv_name, output_file)
        
        elif choice == "7":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                script_path = input("Enter script path: ").strip()
                args = input("Enter script arguments (space separated, optional): ").strip()
                script_args = args.split() if args else []
                manager.run_script(venv_name, script_path, *script_args)
        
        elif choice == "8":
            venvs = manager.list_user_venvs()
            if venvs:
                venv_name = input("Enter environment name: ").strip()
                info = manager.get_venv_info(venv_name)
                if info:
                    print(f"\n📊 Environment Info for '{venv_name}':")
                    print(f"  Path: {info['path']}")
                    print(f"  Python: {info['python_version']}")
                    print(f"  Packages: {info['package_count']}")
        
        elif choice == "9":
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    main()