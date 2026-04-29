"""Standalone HTML template for the graph viewer."""

TEMPLATE = r"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<title>__TITLE__</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  :root {
    --bg: #2e3440; --fg: #eceff4; --muted: #4c566a; --accent: #88c0d0;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--fg); font-family: ui-sans-serif, system-ui, sans-serif; }
  #topbar {
    padding: 12px 20px; border-bottom: 1px solid var(--muted);
    display: flex; gap: 20px; align-items: center; flex-wrap: wrap;
  }
  #topbar h1 { margin: 0; font-size: 18px; }
  #topbar h1 span { color: var(--accent); }
  .stat { color: #d8dee9; font-size: 13px; }
  .stat b { color: var(--accent); }
  .legend { display: flex; gap: 10px; flex-wrap: wrap; font-size: 12px; }
  .legend .chip { display: inline-flex; align-items: center; gap: 5px; }
  .legend .dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
  #network { width: 100vw; height: calc(100vh - 60px); }
  .filter { margin-left: auto; }
  .filter input { background: #3b4252; color: var(--fg); border: 1px solid var(--muted);
                   padding: 6px 10px; border-radius: 6px; width: 220px; }
</style>
</head><body>
<div id="topbar">
  <h1>🧠 <span>clawgraph</span> · __TITLE__</h1>
  <div class="stat">nodes: <b>__N_NODES__</b> · edges: <b>__N_EDGES__</b></div>
  <div class="legend">__LEGEND__</div>
  <div class="filter"><input id="q" placeholder="search…" /></div>
</div>
<div id="network"></div>
<script>
const data = __DATA__;
const nodes = new vis.DataSet(data.nodes);
const edges = new vis.DataSet(data.edges);
const container = document.getElementById("network");
const network = new vis.Network(container, {nodes, edges}, {
  nodes: {
    shape: "dot",
    scaling: {min: 6, max: 40, label: {min: 10, max: 20}},
    font: {color: "#eceff4", size: 12},
  },
  edges: {width: 0.4, color: {opacity: 0.35}, smooth: false},
  physics: {
    solver: "forceAtlas2Based",
    forceAtlas2Based: {gravitationalConstant: -60, springLength: 120},
    stabilization: {iterations: 300},
  },
  interaction: {hover: true, tooltipDelay: 120, multiselect: true},
});
const q = document.getElementById("q");
q.addEventListener("input", () => {
  const term = q.value.toLowerCase().trim();
  if (!term) { nodes.update(data.nodes.map(n => ({id: n.id, hidden: false}))); return; }
  nodes.update(data.nodes.map(n => ({
    id: n.id,
    hidden: !(n.label || "").toLowerCase().includes(term) &&
             !(n.title || "").toLowerCase().includes(term),
  })));
});
</script>
</body></html>
"""
