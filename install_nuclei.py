import requests
import zipfile
import io
import os
import sys
import shutil

def install_nuclei():
    print("Attempting to download and install Nuclei...")
    
    # 1. Get latest release
    try:
        resp = requests.get("https://api.github.com/repos/projectdiscovery/nuclei/releases/latest")
        resp.raise_for_status()
        data = resp.json()
        tag_name = data["tag_name"]
        print(f"Latest version: {tag_name}")
        
        # 2. Find Windows asset
        asset_url = None
        for asset in data["assets"]:
            if "windows_amd64.zip" in asset["name"]:
                asset_url = asset["browser_download_url"]
                break
        
        if not asset_url:
            print("Could not find Windows binary in release assets.")
            return False
            
        # 3. Download
        print(f"Downloading from {asset_url}...")
        r = requests.get(asset_url)
        r.raise_for_status()
        
        # 4. Extract
        print("Extracting...")
        with zipfile.ZipFile(io.BytesIO(r.content)) as z:
            # Extract to a 'bin' directory
            bin_dir = os.path.join(os.getcwd(), "bin")
            os.makedirs(bin_dir, exist_ok=True)
            z.extractall(bin_dir)
            
        nuclei_path = os.path.join(bin_dir, "nuclei.exe")
        if os.path.exists(nuclei_path):
            print(f"Nuclei installed successfully to {nuclei_path}")
            return True
        else:
            print("Extraction failed or file not found.")
            return False
            
    except Exception as e:
        print(f"Error installing Nuclei: {e}")
        return False

if __name__ == "__main__":
    success = install_nuclei()
    sys.exit(0 if success else 1)
