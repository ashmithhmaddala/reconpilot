import networkx as nx
import structlog
from typing import List, Dict, Any, Optional

log = structlog.get_logger()

class AttackGraphBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()

    def build(self, subdomains: List[str], active_results: List[Dict[str, Any]], tech_findings: List[Dict[str, Any]], nuclei_findings: Optional[List[Dict[str, Any]]] = None):
        """
        Build the attack graph from scan results.
        """
        log.info("building_attack_graph")
        
        # Add subdomains
        for sub in subdomains:
            self.graph.add_node(sub, type="domain", label=sub)

        # Add active results (Services)
        for res in active_results:
            domain = res['domain']
            
            if res.get('https'):
                url = f"https://{domain}"
                self.graph.add_node(url, type="service", label=url, protocol="https", status=res['https']['status_code'])
                self.graph.add_edge(domain, url, relation="hosts")
            
            if res.get('http'):
                url = f"http://{domain}"
                self.graph.add_node(url, type="service", label=url, protocol="http", status=res['http']['status_code'])
                self.graph.add_edge(domain, url, relation="hosts")

        # Add technologies
        for finding in tech_findings:
            url = finding['url']
            for tech in finding['technologies']:
                tech_node = f"tech:{tech}"
                self.graph.add_node(tech_node, type="technology", label=tech)
                self.graph.add_edge(url, tech_node, relation="runs")

        # Add Nuclei findings
        if nuclei_findings:
            for finding in nuclei_findings:
                info = finding.get('info', {})
                name = info.get('name', 'Unknown Issue')
                severity = info.get('severity', 'info')
                matched_at = finding.get('matched-at', '')
                
                # Create vulnerability node
                # Use a hash or unique string for ID to avoid duplicates if same issue found multiple times (unlikely for same matched-at)
                vuln_id = f"vuln:{name}:{matched_at}"
                self.graph.add_node(vuln_id, type="vulnerability", label=name, severity=severity, matched_at=matched_at)
                
                # Link to target
                # Try to find the best parent node.
                # matched_at is usually a URL.
                # If we have a service node that matches the base of this URL, link to it.
                
                parent_node = None
                
                # Simple heuristic: check if matched_at starts with any service node label
                # This is O(N*M) but N (nodes) is small.
                
                # Get all service nodes
                service_nodes = [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'service']
                
                # Sort by length descending to match most specific first
                service_nodes.sort(key=len, reverse=True)
                
                for s_node in service_nodes:
                    if matched_at.startswith(s_node):
                        parent_node = s_node
                        break
                
                # If no service node found, try domain nodes
                if not parent_node:
                    domain_nodes = [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'domain']
                    for d_node in domain_nodes:
                        if d_node in matched_at:
                            parent_node = d_node
                            break
                            
                if parent_node:
                    self.graph.add_edge(parent_node, vuln_id, relation="has_vulnerability")
                else:
                    # If we can't link it, maybe add it as an orphan or create a node for the matched_at?
                    # Let's create a service node for the matched_at base if possible, or just leave it.
                    # For now, if we can't link it, we won't add the edge, but the node is added.
                    # Actually, if it's not connected, it might fly away in the graph.
                    # Let's try to extract domain from matched_at and link to that.
                    try:
                        from urllib.parse import urlparse
                        parsed = urlparse(matched_at)
                        if parsed.netloc:
                            # Check if netloc is in domains
                            if self.graph.has_node(parsed.netloc):
                                self.graph.add_edge(parsed.netloc, vuln_id, relation="has_vulnerability")
                    except:
                        pass

        log.info("attack_graph_built", nodes=self.graph.number_of_nodes(), edges=self.graph.number_of_edges())
        return self.graph

    def export_json(self) -> Dict[str, Any]:
        return nx.node_link_data(self.graph)
