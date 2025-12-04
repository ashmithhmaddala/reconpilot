import typer
from typing import Optional
from pathlib import Path
import structlog
from reconpilot.config import ScopeConfig
from reconpilot.discovery.passive import PassiveRecon
from reconpilot.scanner.active import ActiveScanner
from reconpilot.fingerprint.tech import TechFingerprinter
from reconpilot.scanner.nuclei import NucleiRunner
from reconpilot.attack_graph.builder import AttackGraphBuilder
from reconpilot.reporting.html_generator import HTMLReportGenerator
from reconpilot.scanner.browser import BrowserScanner
import json
import asyncio

app = typer.Typer()
log = structlog.get_logger()

@app.command()
def scan(
    target: str = typer.Argument(..., help="Target domain or IP"),
    config: Optional[Path] = typer.Option(None, help="Path to scope config file"),
    active: bool = typer.Option(False, help="Enable active reconnaissance"),
    nuclei: bool = typer.Option(False, help="Enable Nuclei template scanning"),
    browser: bool = typer.Option(False, help="Enable headless browser scanning (Playwright)"),
    output: Optional[Path] = typer.Option(None, help="Path to save JSON results"),
):
    """
    Run a reconnaissance scan against a target.
    """
    typer.echo(f"Starting scan for target: {target}")
    
    scope_config = None
    if config:
        typer.echo(f"Using config file: {config}")
        try:
            scope_config = ScopeConfig.load(config)
            # Override target if provided in config, or validate
            if scope_config.target and scope_config.target != target:
                log.warn("target_mismatch", cli_target=target, config_target=scope_config.target)
        except Exception as e:
            typer.echo(f"Error loading config: {e}")
            raise typer.Exit(code=1)
    
    if active:
        typer.echo("Active reconnaissance enabled")
    
    if nuclei:
        typer.echo("Nuclei scanning enabled")

    log.info("scan_started", target=target, active=active, nuclei=nuclei)

    # Passive Recon
    typer.echo("Running passive reconnaissance...")
    passive_recon = PassiveRecon(target)
    subdomains = passive_recon.run()
    typer.echo(f"Passive recon complete. Found {len(subdomains)} subdomains.")
    for sub in subdomains:
        typer.echo(f"  - {sub}")

    # Active Recon
    if active:
        typer.echo("Running active reconnaissance...")
        scanner = ActiveScanner(subdomains)
        results = scanner.run()
        typer.echo(f"Active scan complete. Probed {len(results)} domains.")
        for res in results:
            if res.get('https'):
                typer.echo(f"  [HTTPS] {res['domain']} - {res['https']['status_code']} - {res['https']['title']}")
            if res.get('http'):
                typer.echo(f"  [HTTP]  {res['domain']} - {res['http']['status_code']} - {res['http']['title']}")

        # Fingerprinting
        typer.echo("Running tech fingerprinting...")
        fingerprinter = TechFingerprinter()
        tech_findings = fingerprinter.run(results)
        for finding in tech_findings:
            if finding['technologies']:
                typer.echo(f"  {finding['url']} -> {', '.join(finding['technologies'])}")

    # Browser Scan
    if browser:
        typer.echo("Running headless browser scan...")
        browser_scanner = BrowserScanner()
        # Scan discovered URLs
        urls_to_scan = []
        if active:
            for res in results:
                if res.get('https'): urls_to_scan.append(f"https://{res['domain']}")
                elif res.get('http'): urls_to_scan.append(f"http://{res['domain']}")
        else:
            urls_to_scan = [f"http://{sub}" for sub in subdomains]

        # Run sequentially for now to avoid resource exhaustion
        for url in urls_to_scan:
            b_res = asyncio.run(browser_scanner.scan(url))
            if b_res['title']:
                typer.echo(f"  [Browser] {url} - {b_res['title']}")
                # Update results or graph with browser data?
                # For now just print.

    # Nuclei Scan
    if nuclei:
        typer.echo("Running Nuclei scan...")
        # We can run nuclei against the main target or all discovered subdomains.
        # For MVP, let's run against the main target or the list of subdomains.
        # Nuclei handles list of targets well, but here we'll just loop or pass the main target for simplicity first.
        # Or better, pass the list of URLs found in active scan.
        
        urls_to_scan = []
        if active:
            for res in results:
                if res.get('https'): urls_to_scan.append(f"https://{res['domain']}")
                elif res.get('http'): urls_to_scan.append(f"http://{res['domain']}")
        else:
            urls_to_scan = [f"http://{sub}" for sub in subdomains] # Fallback

        # For this MVP implementation, I'll just instantiate NucleiRunner for the main target 
        # to demonstrate integration, as passing a list requires a file.
        # TODO: Support list of URLs
        
        runner = NucleiRunner(target)
        if runner.is_available():
            findings = runner.run()
            typer.echo(f"Nuclei scan complete. Found {len(findings)} issues.")
            for finding in findings:
                typer.echo(f"  [{finding.get('info', {}).get('severity', 'UNKNOWN')}] {finding.get('info', {}).get('name')} - {finding.get('matched-at')}")
        else:
            typer.echo("Nuclei binary not found. Skipping.")

    # Build Attack Graph
    typer.echo("Building attack graph...")
    graph_builder = AttackGraphBuilder()
    # We need to pass results. If active was false, results might be empty or undefined.
    # Initialize defaults
    if 'results' not in locals(): results = []
    if 'tech_findings' not in locals(): tech_findings = []
    if 'findings' not in locals(): findings = []
    
    graph = graph_builder.build(subdomains, results, tech_findings, findings)
    
    # Save Results
    if output:
        typer.echo(f"Saving results to {output}...")
        data = graph_builder.export_json()
        with open(output, "w") as f:
            json.dump(data, f, indent=2)
        typer.echo("Results saved.")

@app.command()
def report(
    input: Path = typer.Option(..., help="Input JSON results file"),
    format: str = typer.Option("html", help="Report format (html, json)"),
    output: Path = typer.Option(..., help="Output file path"),
):
    """
    Generate a report from scan results.
    """
    typer.echo(f"Generating {format} report from {input} to {output}")
    
    if not input.exists():
        typer.echo(f"Input file not found: {input}")
        raise typer.Exit(code=1)

    with open(input, "r") as f:
        data = json.load(f)

    if format.lower() == "html":
        generator = HTMLReportGenerator(data)
        generator.generate(output)
        typer.echo("Report generated successfully.")
    else:
        typer.echo(f"Format {format} not supported yet.")
    # Placeholder for reporting logic

if __name__ == "__main__":
    app()
