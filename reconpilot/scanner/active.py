import httpx
import structlog
from typing import List, Dict, Any
import asyncio

log = structlog.get_logger()

class ActiveScanner:
    def __init__(self, subdomains: List[str]):
        self.subdomains = subdomains
        self.results: List[Dict[str, Any]] = []

    async def probe_http(self, domain: str) -> Dict[str, Any]:
        """
        Probe a domain for HTTP/HTTPS services.
        """
        result = {"domain": domain, "http": None, "https": None}
        
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            # Try HTTPS first
            try:
                response = await client.get(f"https://{domain}")
                result["https"] = {
                    "status_code": response.status_code,
                    "title": self._extract_title(response.text),
                    "server": response.headers.get("server"),
                    "content_length": len(response.content),
                    "html": response.text,
                    "headers": dict(response.headers)
                }
                log.info("http_probe_success", url=f"https://{domain}", status=response.status_code)
            except Exception as e:
                log.debug("http_probe_failed", url=f"https://{domain}", error=str(e))

            # Try HTTP
            try:
                response = await client.get(f"http://{domain}")
                result["http"] = {
                    "status_code": response.status_code,
                    "title": self._extract_title(response.text),
                    "server": response.headers.get("server"),
                    "content_length": len(response.content),
                    "html": response.text,
                    "headers": dict(response.headers)
                }
                log.info("http_probe_success", url=f"http://{domain}", status=response.status_code)
            except Exception as e:
                log.debug("http_probe_failed", url=f"http://{domain}", error=str(e))
        
        return result

    def _extract_title(self, html: str) -> str:
        try:
            start = html.find("<title>")
            end = html.find("</title>")
            if start != -1 and end != -1:
                return html[start+7:end].strip()
        except:
            pass
        return ""

    async def run_async(self):
        tasks = [self.probe_http(sub) for sub in self.subdomains]
        self.results = await asyncio.gather(*tasks)
        return self.results

    def run(self):
        return asyncio.run(self.run_async())
