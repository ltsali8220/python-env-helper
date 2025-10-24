import os
import getpass
import sys

# get current user's name
username = getpass.getuser()
winpath = f"C:/Users/{username}/.env"

def check_status():
    env_path = winpath
    if os.path.exists(env_path):
        print("User .env path found ✅")
    else:
        os.makedirs(env_path, exist_ok=True)
        print("User .env folder created 🛠️")
    return env_path

# list only real virtual environments in .env
def venv_list(env_path):
    print("\nDetected user virtual environments:")
    found = False
    for item in os.listdir(env_path):
        item_path = os.path.join(env_path, item)
        pyvenv_file = os.path.join(item_path, 'pyvenv.cfg')
        if os.path.isdir(item_path) and os.path.isfile(pyvenv_file):
            print(f"🔹 {item}")
            found = True
    if not found:
        print("No user virtual environments found.")

# list global virtual environments (only real ones)
def global_venvs():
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

def main():
    env_path = check_status()
    venv_list(env_path)


if __name__ == "__main__":
    main()
