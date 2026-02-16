# backend/core/agents/packager_agent.py

import os
import shutil
import json
import zipfile
from datetime import datetime
from backend.core.base_agent import BaseAgent
from backend.utils.file_utils import ensure_dir, write_file


class PackagerAgent(BaseAgent):
    """
    The PackagerAgent compresses the generated app folder into a distributable ZIP file.
    It can also create a manifest.json containing app metadata like name, features, and libraries.
    """

    def __init__(self):
        super().__init__("PackagerAgent")

    def run(self, app_dir: str, metadata: dict = None, output_dir: str = "packages") -> str:
        """
        Packages the given app directory into a .zip file.
        :param app_dir: Path to generated app directory
        :param metadata: Optional metadata dictionary
        :param output_dir: Directory where .zip files are saved
        :return: Path to the final zip file
        """
        if not os.path.exists(app_dir):
            raise FileNotFoundError(f"App directory not found: {app_dir}")

        ensure_dir(output_dir)

        app_name = os.path.basename(app_dir.rstrip("/"))
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        zip_filename = f"{app_name}_{timestamp}.zip"
        zip_path = os.path.join(output_dir, zip_filename)

        print(f"[{self.name}] Packaging app '{app_name}' → {zip_filename}")

        # Include manifest metadata inside app folder
        manifest_path = os.path.join(app_dir, "manifest.json")
        manifest_data = metadata or {}
        manifest_data.update({
            "app_name": app_name,
            "packaged_at": datetime.now().isoformat(),
            "output_zip": zip_filename
        })
        write_file(manifest_path, json.dumps(manifest_data, indent=2))

        # Zip the folder
        self._zip_directory(app_dir, zip_path)
        print(f"[{self.name}] ✅ Packaging complete: {zip_path}")

        return zip_path

    def _zip_directory(self, folder_path: str, zip_path: str):
        """
        Helper function to zip an entire folder (including subfolders).
        """
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, _, files in os.walk(folder_path):
                for file in files:
                    abs_path = os.path.join(root, file)
                    rel_path = os.path.relpath(abs_path, start=os.path.dirname(folder_path))
                    zipf.write(abs_path, rel_path)
