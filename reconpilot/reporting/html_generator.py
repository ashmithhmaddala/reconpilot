import json
from pathlib import Path
from typing import Dict, Any
import structlog

log = structlog.get_logger()

class HTMLReportGenerator:
    def __init__(self, data: Dict[str, Any]):
        self.data = data

    def generate(self, output_path: Path):
        """
        Generate HTML report.
        """
        log.info("generating_html_report", output=str(output_path))
        
        nodes = self.data.get("nodes", [])
        # Support both 'links' and 'edges' keys
        links = self.data.get("links", self.data.get("edges", []))
        
        # Convert NetworkX node-link data to Vis.js format
        vis_nodes = []
        for node in nodes:
            vis_node = {
                "id": node["id"],
                "label": node.get("label", node["id"]),
                "group": node.get("type", "default"),
                "title": self._format_tooltip(node) # Tooltip on hover
            }
            vis_nodes.append(vis_node)

        vis_edges = []
        for link in links:
            vis_edge = {
                "from": link["source"],
                "to": link["target"],
                "label": link.get("relation", ""),
                "arrows": "to"
            }
            vis_edges.append(vis_edge)

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ReconPilot Report</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-color: #0B1120; /* Deep dark slate */
            --surface-bg: rgba(15, 23, 42, 0.7);
            --surface-border: rgba(51, 65, 85, 0.5);
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent-color: #38bdf8; /* Sky blue */
            --accent-glow: rgba(56, 189, 248, 0.2);
            --success-color: #10b981;
            --danger-color: #ef4444;
            --warning-color: #f59e0b;
            --card-bg: rgba(30, 41, 59, 0.4);
        }}
        
        * {{ box-sizing: border-box; }}
        
        body {{ 
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; 
            margin: 0; 
            padding: 0; 
            background-color: var(--bg-color); 
            background-image: 
                radial-gradient(circle at 15% 50%, rgba(56, 189, 248, 0.08), transparent 25%), 
                radial-gradient(circle at 85% 30%, rgba(16, 185, 129, 0.08), transparent 25%);
            color: var(--text-primary);
            height: 100vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }}

        /* Loading Overlay */
        #loading {{
            position: fixed;
            inset: 0;
            background: var(--bg-color);
            z-index: 100;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            transition: opacity 0.5s ease;
        }}
        
        .loader {{
            width: 48px;
            height: 48px;
            border: 3px solid var(--text-secondary);
            border-bottom-color: var(--accent-color);
            border-radius: 50%;
            animation: rotation 1s linear infinite;
            margin-bottom: 16px;
        }}

        @keyframes rotation {{
            0% {{ transform: rotate(0deg); }}
            100% {{ transform: rotate(360deg); }}
        }}

        /* Header Styles */
        header {{
            background: var(--surface-bg);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            height: 70px;
            padding: 0 32px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--surface-border);
            z-index: 50;
        }}

        .brand {{
            display: flex;
            align-items: center;
            gap: 16px;
        }}

        .brand-logo {{
            width: 36px;
            height: 36px;
            background: linear-gradient(135deg, #0ea5e9, #2563eb);
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 800;
            font-size: 20px;
            box-shadow: 0 0 15px var(--accent-glow);
            position: relative;
            overflow: hidden;
        }}
        
        .brand-logo::after {{
            content: '';
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: linear-gradient(45deg, transparent 40%, rgba(255,255,255,0.2) 50%, transparent 60%);
        }}

        .brand-info {{
            display: flex;
            flex-direction: column;
            gap: 2px;
        }}

        .brand-title {{
            font-size: 1.1rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: var(--text-primary);
        }}

        .brand-subtitle {{
            font-size: 0.75rem;
            color: var(--text-secondary);
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        .header-actions {{
            display: flex;
            align-items: center;
            gap: 20px;
        }}

        .stat-group {{
            display: flex;
            gap: 12px;
            padding-right: 20px;
            border-right: 1px solid var(--surface-border);
        }}

        .stat-badge {{
            display: flex;
            flex-direction: column;
            align-items: flex-end;
        }}

        .stat-value {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 1.1rem;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1;
        }}

        .stat-label {{
            font-size: 0.7rem;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-top: 4px;
        }}

        .btn {{
            background: rgba(56, 189, 248, 0.1);
            color: var(--accent-color);
            border: 1px solid rgba(56, 189, 248, 0.2);
            padding: 10px 20px;
            border-radius: 8px;
            font-size: 0.9rem;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .btn:hover {{
            background: rgba(56, 189, 248, 0.2);
            box-shadow: 0 0 15px var(--accent-glow);
            transform: translateY(-1px);
        }}

        /* Main Layout */
        .main-container {{
            display: flex;
            flex: 1;
            position: relative;
            height: calc(100vh - 70px);
        }}
        
        #mynetwork {{
            flex: 1;
            background-color: transparent;
            outline: none;
        }}

        /* Sidebar */
        .sidebar {{
            width: 420px;
            background: rgba(15, 23, 42, 0.85);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border-left: 1px solid var(--surface-border);
            display: flex;
            flex-direction: column;
            box-shadow: -10px 0 30px rgba(0, 0, 0, 0.3);
            transform: translateX(100%);
            transition: transform 0.4s cubic-bezier(0.16, 1, 0.3, 1);
            position: absolute;
            right: 0;
            top: 0;
            bottom: 0;
            z-index: 40;
        }}

        .sidebar.open {{
            transform: translateX(0);
        }}
        
        .sidebar-header {{
            padding: 24px;
            border-bottom: 1px solid var(--surface-border);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}

        .sidebar-title {{ 
            font-size: 1.2rem; 
            font-weight: 600; 
            color: var(--text-primary);
            letter-spacing: -0.01em;
        }}

        .close-btn {{ 
            background: transparent; 
            border: none; 
            color: var(--text-secondary); 
            cursor: pointer; 
            width: 32px;
            height: 32px;
            border-radius: 8px;
            transition: all 0.2s;
            display: flex;
            align-items: center;
            justify-content: center;
        }}

        .close-btn:hover {{ 
            color: var(--text-primary); 
            background: rgba(255,255,255,0.05);
        }}

        .sidebar-content {{
            padding: 24px;
            overflow-y: auto;
            flex: 1;
        }}

        .detail-group {{
            background: var(--card-bg);
            border: 1px solid var(--surface-border);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 20px;
        }}

        .detail-row {{ 
            margin-bottom: 16px; 
        }}
        
        .detail-row:last-child {{ margin-bottom: 0; }}

        .detail-label {{ 
            font-size: 0.7rem; 
            color: var(--text-secondary); 
            text-transform: uppercase; 
            letter-spacing: 0.05em; 
            margin-bottom: 6px; 
            font-weight: 600;
        }}

        .detail-value {{ 
            font-size: 0.95rem; 
            word-break: break-all; 
            line-height: 1.6;
            color: var(--text-primary);
        }}

        .detail-value code {{ 
            background: rgba(0, 0, 0, 0.3); 
            padding: 4px 8px; 
            border-radius: 6px; 
            font-family: 'JetBrains Mono', monospace; 
            font-size: 0.85rem;
            color: #e2e8f0;
            border: 1px solid rgba(255,255,255,0.05);
            display: inline-block;
        }}

        /* Legend */
        .legend {{
            position: absolute;
            bottom: 32px;
            left: 32px;
            background: rgba(15, 23, 42, 0.8);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            padding: 20px;
            border-radius: 16px;
            border: 1px solid var(--surface-border);
            box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.2);
            min-width: 200px;
            transition: opacity 0.3s;
        }}

        .legend:hover {{
            opacity: 1;
        }}

        .legend-title {{
            font-size: 0.75rem;
            font-weight: 700;
            color: var(--text-secondary);
            text-transform: uppercase;
            letter-spacing: 0.1em;
            margin-bottom: 16px;
            padding-bottom: 8px;
            border-bottom: 1px solid rgba(255,255,255,0.05);
        }}

        .legend-item {{ 
            display: flex; 
            align-items: center; 
            margin-bottom: 10px; 
            font-size: 0.9rem; 
            color: var(--text-primary);
            font-weight: 500;
        }}
        
        .legend-item:last-child {{ margin-bottom: 0; }}
        
        .legend-dot {{ 
            width: 12px; 
            height: 12px; 
            border-radius: 50%; 
            margin-right: 12px; 
            box-shadow: 0 0 10px rgba(0,0,0,0.2);
            position: relative;
        }}
        
        .legend-dot::after {{
            content: '';
            position: absolute;
            inset: 0;
            border-radius: 50%;
            box-shadow: inset 0 0 0 1px rgba(255,255,255,0.2);
        }}

        /* Custom Controls */
        .controls {{
            position: absolute;
            bottom: 32px;
            right: 32px;
            display: flex;
            flex-direction: column;
            gap: 8px;
        }}

        .control-btn {{
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background: rgba(15, 23, 42, 0.8);
            backdrop-filter: blur(12px);
            border: 1px solid var(--surface-border);
            color: var(--text-primary);
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: all 0.2s;
            font-size: 1.2rem;
        }}

        .control-btn:hover {{
            background: rgba(30, 41, 59, 0.9);
            transform: translateY(-2px);
        }}

        /* Scrollbar */
        ::-webkit-scrollbar {{ width: 6px; }}
        ::-webkit-scrollbar-track {{ background: transparent; }}
        ::-webkit-scrollbar-thumb {{ background: rgba(148, 163, 184, 0.2); border-radius: 3px; }}
        ::-webkit-scrollbar-thumb:hover {{ background: rgba(148, 163, 184, 0.4); }}
    </style>
</head>
<body>
    <div id="loading">
        <div class="loader"></div>
        <div style="color: var(--text-secondary); font-size: 0.9rem; letter-spacing: 0.05em;">INITIALIZING VISUALIZATION</div>
    </div>

    <header>
        <div class="brand">
            <div class="brand-logo">R</div>
            <div class="brand-info">
                <div class="brand-title">ReconPilot</div>
                <div class="brand-subtitle">Attack Surface Report</div>
            </div>
        </div>
        
        <div class="header-actions">
            <div class="stat-group">
                <div class="stat-badge">
                    <span class="stat-value">{len(nodes)}</span>
                    <span class="stat-label">Nodes</span>
                </div>
                <div class="stat-badge" style="margin-left: 16px;">
                    <span class="stat-value">{len(links)}</span>
                    <span class="stat-label">Edges</span>
                </div>
            </div>
            <button class="btn" onclick="alert('Export feature coming soon!')">
                <svg width="16" height="16" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-4l-4 4m0 0l-4-4m4 4V4"></path>
                </svg>
                Export Data
            </button>
        </div>
    </header>

    <div class="main-container">
        <div id="mynetwork"></div>
        
        <div class="legend">
            <div class="legend-title">Asset Types</div>
            <div class="legend-item"><div class="legend-dot" style="background: #38bdf8; box-shadow: 0 0 10px rgba(56, 189, 248, 0.4);"></div>Domain Asset</div>
            <div class="legend-item"><div class="legend-dot" style="background: #f43f5e; box-shadow: 0 0 10px rgba(244, 63, 94, 0.4);"></div>Service (HTTP/S)</div>
            <div class="legend-item"><div class="legend-dot" style="background: #10b981; box-shadow: 0 0 10px rgba(16, 185, 129, 0.4);"></div>Technology</div>
            <div class="legend-item"><div class="legend-dot" style="background: #ef4444; box-shadow: 0 0 10px rgba(239, 68, 68, 0.4);"></div>Vulnerability</div>
        </div>

        <div class="controls">
            <button class="control-btn" onclick="network.moveTo({{scale: 1.5}})">+</button>
            <button class="control-btn" onclick="network.moveTo({{scale: 0.5}})">-</button>
            <button class="control-btn" onclick="network.fit({{animation: true}})">⛶</button>
        </div>

        <div id="sidebar" class="sidebar">
            <div class="sidebar-header">
                <div class="sidebar-title">Asset Details</div>
                <button class="close-btn" onclick="closeSidebar()">
                    <svg width="20" height="20" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path>
                    </svg>
                </button>
            </div>
            <div id="node-details" class="sidebar-content">
                <div style="text-align: center; color: var(--text-secondary); margin-top: 60px;">
                    <svg width="48" height="48" fill="none" stroke="currentColor" viewBox="0 0 24 24" style="margin-bottom: 16px; opacity: 0.5;">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
                    </svg>
                    <p style="font-size: 0.9rem;">Select a node from the graph<br>to view detailed information.</p>
                </div>
            </div>
        </div>
    </div>

    <script type="text/javascript">
        var nodes = new vis.DataSet({json.dumps(vis_nodes)});
        var edges = new vis.DataSet({json.dumps(vis_edges)});
        var rawNodes = {json.dumps(nodes)};

        var container = document.getElementById('mynetwork');
        var data = {{
            nodes: nodes,
            edges: edges
        }};
        var options = {{
            nodes: {{
                shape: 'dot',
                size: 20,
                font: {{
                    size: 14,
                    color: '#f1f5f9',
                    face: 'Inter',
                    strokeWidth: 3,
                    strokeColor: '#0B1120',
                    vadjust: -35
                }},
                borderWidth: 2,
                shadow: {{
                    enabled: true,
                    color: 'rgba(0,0,0,0.3)',
                    size: 15,
                    x: 0,
                    y: 5
                }}
            }},
            edges: {{
                width: 1,
                color: {{ color: '#334155', highlight: '#38bdf8', opacity: 0.4 }},
                smooth: {{ type: 'continuous', roundness: 0.4 }},
                arrows: {{ to: {{ enabled: true, scaleFactor: 0.5 }} }},
                selectionWidth: 2,
                hoverWidth: 1.5
            }},
            groups: {{
                domain: {{ 
                    color: {{ background: '#0ea5e9', border: '#38bdf8' }}, 
                    shape: 'hexagon',
                    size: 28,
                    font: {{ vadjust: -40 }}
                }},
                service: {{ 
                    color: {{ background: '#e11d48', border: '#f43f5e' }}, 
                    shape: 'box',
                    size: 16,
                    font: {{ vadjust: 0, color: '#ffffff' }},
                    margin: 10,
                    borderWidth: 0
                }},
                technology: {{ 
                    color: {{ background: '#059669', border: '#10b981' }}, 
                    shape: 'dot',
                    size: 12
                }},
                vulnerability: {{ 
                    color: {{ background: '#ef4444', border: '#f87171' }}, 
                    shape: 'diamond',
                    size: 20,
                    font: {{ vadjust: -30 }}
                }}
            }},
            physics: {{
                stabilization: {{
                    enabled: true,
                    iterations: 1000,
                    updateInterval: 25
                }},
                barnesHut: {{
                    gravitationalConstant: -2000,
                    centralGravity: 0.3,
                    springLength: 95,
                    springConstant: 0.04,
                    damping: 0.3,
                    avoidOverlap: 0.1
                }},
                minVelocity: 0.75
            }},
            interaction: {{
                hover: true,
                tooltipDelay: 200,
                zoomView: true,
                navigationButtons: false,
                keyboard: true,
                hideEdgesOnDrag: true
            }}
        }};
        
        var network = new vis.Network(container, data, options);

        // Remove loading screen when stabilized
        network.once("stabilizationIterationsDone", function() {{
            document.getElementById('loading').style.opacity = '0';
            setTimeout(() => {{
                document.getElementById('loading').style.display = 'none';
            }}, 500);
        }});

        network.on("click", function (params) {{
            if (params.nodes.length > 0) {{
                var nodeId = params.nodes[0];
                var nodeData = rawNodes.find(n => n.id === nodeId);
                showDetails(nodeData);
            }} else {{
                closeSidebar();
            }}
        }});

        function showDetails(node) {{
            var sidebar = document.getElementById('sidebar');
            var content = document.getElementById('node-details');
            
            var html = '';
            var otherProps = '';
            
            for (var key in node) {{
                if (key !== 'id' && key !== 'label' && key !== 'type') {{
                    otherProps += `
                        <div class="detail-row">
                            <div class="detail-label">${{key}}</div>
                            <div class="detail-value"><code>${{node[key]}}</code></div>
                        </div>
                    `;
                }}
            }}
            
            html = `
                <div class="detail-group">
                    <div class="detail-row">
                        <div class="detail-label">Type</div>
                        <div class="detail-value">
                            <span style="
                                display: inline-block;
                                padding: 4px 10px;
                                border-radius: 20px;
                                background: rgba(56, 189, 248, 0.1);
                                color: var(--accent-color);
                                font-size: 0.8rem;
                                font-weight: 600;
                                border: 1px solid rgba(56, 189, 248, 0.2);
                                text-transform: uppercase;
                            ">${{node.type}}</span>
                        </div>
                    </div>
                    <div class="detail-row">
                        <div class="detail-label">Identifier</div>
                        <div class="detail-value" style="font-size: 1.1rem; font-weight: 600;">${{node.id}}</div>
                    </div>
                </div>
            `;
            
            if (otherProps) {{
                html += `<div class="detail-group">${{otherProps}}</div>`;
            }}

            content.innerHTML = html;
            sidebar.classList.add('open');
        }}

        function closeSidebar() {{
            document.getElementById('sidebar').classList.remove('open');
        }}
    </script>
</body>
</html>
        """
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        
        log.info("report_generated")

    def _format_tooltip(self, node: Dict[str, Any]) -> str:
        """
        Create a simple HTML tooltip.
        """
        lines = [f"<strong>{node.get('label', node['id'])}</strong>"]
        for k, v in node.items():
            if k not in ['id', 'label', 'type']:
                lines.append(f"{k}: {v}")
        return "<br>".join(lines)

