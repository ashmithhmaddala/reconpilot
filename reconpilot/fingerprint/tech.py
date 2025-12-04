from Wappalyzer import Wappalyzer, WebPage
import structlog
from typing import Dict, Any, List

log = structlog.get_logger()

class TechFingerprinter:
    def __init__(self):
        self.wappalyzer = Wappalyzer.latest()

    def analyze(self, url: str, html: str, headers: Dict[str, str]) -> Dict[str, Any]:
        """
        Analyze a webpage for technologies.
        """
        try:
            webpage = WebPage(url, html, headers)
            technologies = self.wappalyzer.analyze(webpage)
            log.info("tech_detected", url=url, technologies=list(technologies))
            return {"url": url, "technologies": list(technologies)}
        except Exception as e:
            log.error("fingerprint_failed", url=url, error=str(e))
            return {"url": url, "technologies": []}

    def run(self, scan_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        findings = []
        for res in scan_results:
            # Check HTTPS
            if res.get('https'):
                data = res['https']
                tech = self.analyze(f"https://{res['domain']}", data.get('html', ''), data.get('headers', {}))
                findings.append(tech)
            
            # Check HTTP
            if res.get('http'):
                data = res['http']
                tech = self.analyze(f"http://{res['domain']}", data.get('html', ''), data.get('headers', {}))
                findings.append(tech)
                
        return findings
