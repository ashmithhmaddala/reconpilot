import dns.resolver
import structlog
import httpx
import json
from typing import List, Set

log = structlog.get_logger()

class PassiveRecon:
    def __init__(self, target: str):
        self.target = target
        self.subdomains: Set[str] = set()

    def resolve_dns(self) -> List[str]:
        """
        Perform basic DNS resolution for the target and common subdomains.
        """
        log.info("starting_dns_resolution", target=self.target)
        found = []
        
        # Basic check for the main target
        try:
            answers = dns.resolver.resolve(self.target, 'A')
            for rdata in answers:
                log.info("dns_found", domain=self.target, ip=rdata.to_text())
                found.append((self.target, rdata.to_text()))
                self.subdomains.add(self.target)
        except Exception as e:
            log.warn("dns_resolution_failed", domain=self.target, error=str(e))

        return found

    def query_crtsh(self):
        """
        Query crt.sh for subdomains.
        """
        log.info("starting_crtsh_lookup", target=self.target)
        url = f"https://crt.sh/?q=%.{self.target}&output=json"
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(url)
                if response.status_code == 200:
                    try:
                        data = response.json()
                        for entry in data:
                            name_value = entry.get('name_value', '')
                            # crt.sh can return multi-line strings
                            for sub in name_value.split('\n'):
                                sub = sub.strip()
                                if sub and not sub.startswith('*'):
                                    self.subdomains.add(sub)
                                    log.debug("crtsh_found", subdomain=sub)
                    except json.JSONDecodeError:
                         log.warn("crtsh_invalid_json")
                else:
                    log.warn("crtsh_failed", status_code=response.status_code)
        except Exception as e:
            log.warn("crtsh_error", error=str(e))

    def query_hackertarget(self):
        """
        Query HackerTarget API for subdomains.
        """
        log.info("starting_hackertarget_lookup", target=self.target)
        url = f"https://api.hackertarget.com/hostsearch/?q={self.target}"
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(url)
                if response.status_code == 200:
                    lines = response.text.split('\n')
                    for line in lines:
                        if ',' in line:
                            sub = line.split(',')[0].strip()
                            if sub and sub != "error":
                                self.subdomains.add(sub)
                                log.debug("hackertarget_found", subdomain=sub)
                else:
                    log.warn("hackertarget_failed", status_code=response.status_code)
        except Exception as e:
            log.warn("hackertarget_error", error=str(e))

    def query_jldc(self):
        """
        Query jldc.me (Anubis) for subdomains.
        """
        log.info("starting_jldc_lookup", target=self.target)
        url = f"https://jldc.me/anubis/subdomains/{self.target}"
        try:
            with httpx.Client(timeout=30.0) as client:
                response = client.get(url)
                if response.status_code == 200:
                    try:
                        data = response.json()
                        for sub in data:
                            if sub:
                                self.subdomains.add(sub)
                                log.debug("jldc_found", subdomain=sub)
                    except Exception:
                        pass
                else:
                    log.warn("jldc_failed", status_code=response.status_code)
        except Exception as e:
            log.warn("jldc_error", error=str(e))

    def run(self):
        """
        Run all passive reconnaissance tasks.
        """
        self.resolve_dns()
        self.query_crtsh()
        self.query_hackertarget()
        self.query_jldc()
        return list(self.subdomains)
