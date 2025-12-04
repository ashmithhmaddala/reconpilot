# ReconPilot

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**ReconPilot** is a reconnaissance tool designed to make sense of attack surfaces. Instead of just generating long lists of subdomains and IP addresses, it builds an interactive **attack graph** that visualizes how assets, services, and vulnerabilities are actually connected.

I built this to solve a common problem in security assessments: data overload. By combining passive OSINT, active probing, and vulnerability scanning into a single graph-based view, ReconPilot helps researchers spot relationships and critical paths that might be missed in a spreadsheet.

## 🚀 Key Features

*   **Visual Reconnaissance**: Uses `NetworkX` and `Vis.js` to turn scan data into an interactive, physics-enabled graph.
*   **Hybrid Discovery**:
    *   **Passive**: Aggregates data from DNS, Certificate Transparency logs (crt.sh), and APIs like HackerTarget.
    *   **Active**: Probes HTTP/S services, fingerprints technologies, and runs headless browser checks via `Playwright`.
*   **Vulnerability Context**: Integrates with **Nuclei** to map CVEs and misconfigurations directly to the assets they affect.
*   **Clean Reporting**: Outputs a self-contained, dark-mode HTML dashboard. No complex server setup required—just open the file.
*   **Async Core**: Built on Python's `asyncio` to handle concurrent scanning efficiently.

## 🛠️ How It Works

The tool runs as a pipeline:
1.  **Discovery**: Finds subdomains using multiple OSINT sources.
2.  **Scanning**: Validates which assets are live, identifies their tech stack, and checks for vulnerabilities.
3.  **Graphing**: Constructs a directed graph where nodes are assets (Domains, URLs) and edges are relationships (hosts, runs, has_vulnerability).
4.  **Reporting**: Compiles everything into a single HTML file for easy sharing and analysis.

## 📦 Installation

### Prerequisites
*   Python 3.10+
*   [Nuclei](https://github.com/projectdiscovery/nuclei) (Optional, for vulnerability scanning)

### Setup

1.  **Clone the repository**
    ```bash
    git clone https://github.com/ashmithhmaddala/reconpilot.git
    cd reconpilot
    ```

2.  **Install dependencies**
    ```bash
    pip install -e .
    ```

3.  **Install Playwright browsers**
    ```bash
    playwright install chromium
    ```

## 💻 Usage

ReconPilot provides a streamlined CLI interface.

### Quick Start
Run a full scan and generate a report in one command:

```bash
# Windows
.\fullscan.bat example.com

# Linux/Mac
reconpilot scan example.com --active --nuclei --output results.json
reconpilot report --input results.json --output report.html
```

### Advanced Usage

**1. Scan a Target**
```bash
python -m reconpilot.cli scan example.com --active --nuclei --output results.json
```
*   `--active`: Enables HTTP probing and tech fingerprinting.
*   `--nuclei`: Enables vulnerability scanning.

**2. Generate Report**
```bash
python -m reconpilot.cli report --input results.json --output report.html
```

## 📊 Visualization

The generated report features an interactive force-directed graph:
*   **Blue Hexagons**: Domain Assets
*   **Red Boxes**: Live Services (HTTP/S)
*   **Green Dots**: Detected Technologies
*   **Red Diamonds**: Vulnerabilities

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1.  Fork the Project
2.  Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3.  Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the Branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

## ⚠️ Disclaimer

This tool is for educational and authorized security testing purposes only. The developers assume no liability and are not responsible for any misuse or damage caused by this program.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
