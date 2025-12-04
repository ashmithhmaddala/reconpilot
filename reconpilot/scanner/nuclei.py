import subprocess
import structlog
import shutil
from typing import List, Dict, Any
import json
import tempfile
from pathlib import Path

log = structlog.get_logger()

class NucleiRunner:
    def __init__(self, target: str):
        self.target = target
        # Check system PATH first, then local bin directory
        self.binary_path = shutil.which("nuclei")
        if not self.binary_path:
            local_bin = Path.cwd() / "bin" / "nuclei.exe"
            if local_bin.exists():
                self.binary_path = str(local_bin)

    def is_available(self) -> bool:
        return self.binary_path is not None

    def run(self) -> List[Dict[str, Any]]:
        """
        Run Nuclei scan against the target.
        """
        if not self.is_available():
            log.warn("nuclei_not_found", msg="Nuclei binary not found in PATH. Skipping Nuclei scan.")
            return []

        log.info("starting_nuclei_scan", target=self.target)
        
        findings = []
        
        # Create a temporary file for JSON output
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            output_file = tmp.name

        try:
            # Basic Nuclei command: nuclei -u target -json-export output_file
            # We might want to add -t for templates or -s for severity
            cmd = [
                self.binary_path,
                "-u", self.target,
                "-json-export", output_file,
                "-silent" # Suppress banner
            ]
            
            process = subprocess.run(cmd, capture_output=True, text=True)
            
            if process.returncode != 0:
                log.error("nuclei_scan_failed", error=process.stderr, stdout=process.stdout)
                return []

            # Read results
            if Path(output_file).exists():
                with open(output_file, "r") as f:
                    try:
                        # -json-export outputs a JSON array
                        data = json.load(f)
                        if isinstance(data, list):
                            findings.extend(data)
                        else:
                            findings.append(data)
                    except json.JSONDecodeError:
                        # Fallback for JSONL or empty file
                        f.seek(0)
                        for line in f:
                            if line.strip():
                                try:
                                    findings.append(json.loads(line))
                                except:
                                    pass
                
                # Clean up
                Path(output_file).unlink()
                
            log.info("nuclei_scan_complete", findings_count=len(findings))
            return findings

        except Exception as e:
            log.error("nuclei_execution_error", error=str(e))
            if Path(output_file).exists():
                Path(output_file).unlink()
            return []
