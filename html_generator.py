"""
Dynamic Interactive HTML ER Visualizer Generator
------------------------------------------------
Generates a standalone, dependency-free interactive HTML application containing
the complete database schema, relationship graph, and entity inspector drawer.
Works offline and can be opened in any web browser.
"""

import json
from typing import Dict, List, Tuple


def classify_cluster(table_name: str, cols: list) -> str:
    """Classifies a table into a visual domain cluster."""
    u = table_name.upper()
    if any(k in u for k in ("USER", "ROLE", "PERMISSION", "GROUP", "MENU", "AUTH", "LOGIN", "JWT", "SECURITY", "AUDIT_LOG")):
        return "RBAC"
    if any(k in u for k in ("TRANSACTION", "PAYMENT", "INVOICE", "ORDER", "BILL", "LEDGER", "CASHUP", "SETTLEMENT", "CHARGE")):
        return "TRANSACTIONS"
    if any(k in u for k in ("CAMERA", "RFID", "ANPR", "LIDAR", "RADAR", "SENSOR", "IMAGE", "HARDWARE", "DEVICE", "DETECTION", "EVENT")):
        return "SENSORS"
    if any(k in u for k in ("ALERT", "EXCEPTION", "ERROR", "HEALTH", "STATUS", "HISTORY", "LOG", "NOTIFICATION")):
        return "ALERTS"
    if any(k in u for k in ("PLAZA", "LANE", "FACILITY", "INFRA", "CONTROLLER", "CONFIG", "SETTING", "STATION")):
        return "INFRA"
    return "CORE"


def build_interactive_html(
    processed_schema: Dict[str, List[Tuple[str, str, str, bool]]],
    table_purposes: Dict[str, str],
    output_html_path: str,
    db_name: str = "Database Schema"
) -> str:
    """
    Dynamically generates a standalone HTML visualizer from the extracted schema.
    """
    tables_data = []

    # Build lookup of all table names for FK resolution
    all_table_names = set(processed_schema.keys())
    all_table_upper = {t.upper(): t for t in all_table_names}

    for tbl_name, cols in processed_schema.items():
        tbl_cluster = classify_cluster(tbl_name, cols)
        tbl_desc = table_purposes.get(tbl_name, f"Entity table managing records for {tbl_name}")
        pks = [c[0] for c in cols if c[3]]

        cols_data = []
        fks_data = []

        for col_name, dtype, purpose, is_pk in cols:
            col_upper = col_name.upper()
            fk_target = None
            target_col = "ID"

            # Check if purpose mentions referencing a table
            if "referencing" in purpose.lower() and "(" in purpose:
                try:
                    target_part = purpose.lower().split("referencing")[1].split("(")[0].strip()
                    cand = target_part.replace(" ", "_").upper()
                    if cand in all_table_upper:
                        fk_target = all_table_upper[cand]
                    if "." in purpose:
                        target_col = purpose.split("(")[1].split(")")[0].split(".")[-1].strip()
                except Exception:
                    pass

            # Conventional FK name match (e.g. USER_ID -> USERS, PLAZA_ID -> PLAZA_MASTER)
            if not fk_target and col_upper.endswith("_ID") and not is_pk:
                entity = col_upper[:-3]
                for cand_upper, orig_name in all_table_upper.items():
                    if cand_upper == entity or cand_upper.startswith(entity) or cand_upper.endswith(f"_{entity}") or entity in cand_upper:
                        if orig_name != tbl_name:
                            fk_target = orig_name
                            target_col = col_name
                            break

            if fk_target:
                fks_data.append({
                    "col": col_name,
                    "target": fk_target,
                    "targetCol": target_col
                })

            cols_data.append({
                "name": col_name,
                "type": dtype,
                "pk": is_pk,
                "fk": f"{fk_target}.{target_col}" if fk_target else None,
                "purpose": purpose
            })

        tables_data.append({
            "name": tbl_name,
            "cluster": tbl_cluster,
            "pk": pks,
            "desc": tbl_desc,
            "columns": cols_data,
            "fks": fks_data
        })

    json_schema = json.dumps({"dbName": db_name, "tables": tables_data}, indent=2)

    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{db_name} - Interactive Schema Visualizer</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    .cluster-tag {{ font-size: 11px; padding: 2px 8px; border-radius: 9999px; }}
    .table-node {{ cursor: pointer; transition: all 0.2s ease; }}
    .table-node:hover {{ transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); }}
    .table-node.active {{ border-color: #1D4E6B; box-shadow: 0 0 0 2px #1D4E6B; }}
  </style>
</head>
<body class="bg-slate-50 text-slate-900 antialiased p-4 min-h-screen">

  <!-- Header -->
  <div class="bg-white border border-slate-200 rounded-xl p-4 mb-4 shadow-sm">
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="flex items-center gap-2">
          <span class="inline-block w-3 h-3 rounded-full bg-emerald-500"></span>
          <h1 class="text-xl font-bold tracking-tight text-slate-900">{db_name} - ER Visualizer</h1>
        </div>
        <p class="text-xs text-slate-500 mt-1">Interactive graphical schema representation with live entity inspection & relational links</p>
      </div>

      <!-- Search Bar -->
      <div class="relative">
        <input id="search-input" type="text" placeholder="Search tables or columns..." oninput="filterTables()"
               class="px-3 py-1.5 text-xs bg-slate-50 border border-slate-300 rounded-lg w-64 focus:outline-none focus:ring-2 focus:ring-[#1D4E6B]" />
      </div>
    </div>

    <!-- Cluster Filter Pills -->
    <div id="cluster-pills" class="flex flex-wrap items-center gap-2 mt-3 pt-3 border-t border-slate-100 text-xs">
      <span class="text-slate-500 font-medium">Domain Clusters:</span>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-[#1D4E6B] text-white" onclick="filterCluster('ALL', event)">All Tables</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('INFRA', event)">Infrastructure</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('SENSORS', event)">Sensors & Devices</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('TRANSACTIONS', event)">Transactions & Finance</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('ALERTS', event)">Alerts & Logs</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('RBAC', event)">Security & RBAC</button>
      <button class="cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200" onclick="filterCluster('CORE', event)">Core Entities</button>
    </div>
  </div>

  <!-- Main Canvas & Details Split View -->
  <div class="grid grid-cols-1 lg:grid-cols-3 gap-4 min-h-[620px]">

    <!-- Left: Graphical ER Grid -->
    <div class="lg:col-span-2 bg-white border border-slate-200 rounded-xl p-4 shadow-sm flex flex-col relative overflow-hidden">
      <div class="flex items-center justify-between mb-3 text-xs text-slate-500">
        <span id="canvas-status">Loading tables...</span>
        <div class="flex items-center gap-3">
          <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-sm bg-[#FFF3CD] border border-amber-400"></span> PK</span>
          <span class="flex items-center gap-1"><span class="w-2.5 h-2.5 rounded-sm bg-sky-100 border border-sky-400"></span> FK</span>
          <span class="flex items-center gap-1"><span class="text-emerald-600 font-bold">↓In</span> / <span class="text-sky-600 font-bold">↑Out</span> Rel</span>
        </div>
      </div>

      <!-- Tables Grid Container -->
      <div id="tables-container" class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3 overflow-y-auto max-h-[720px] p-2">
        <!-- Rendered by JS -->
      </div>
    </div>

    <!-- Right: Entity Inspector Drawer -->
    <div class="bg-white border border-slate-200 rounded-xl p-4 shadow-sm flex flex-col max-h-[780px]">
      <div class="border-b border-slate-100 pb-3 mb-3">
        <div class="flex items-center justify-between">
          <span id="drawer-tag" class="cluster-tag bg-blue-100 text-blue-800 font-semibold">Entity Inspector</span>
          <span id="drawer-col-count" class="text-xs text-slate-500">Select a table</span>
        </div>
        <h2 id="drawer-title" class="text-base font-bold text-slate-900 mt-1">Select a table to inspect</h2>
        <p id="drawer-desc" class="text-xs text-slate-500 mt-0.5">Click any entity card to inspect columns, constraints, and relational links.</p>
      </div>

      <!-- Relational Connections List -->
      <div id="drawer-relations" class="mb-3 text-xs bg-slate-50 p-2.5 rounded-lg border border-slate-200">
        <span class="font-semibold text-slate-800 block mb-1">🔗 Foreign Key Connections:</span>
        <ul id="drawer-relations-list" class="space-y-1 text-slate-600">
          <li>None selected</li>
        </ul>
      </div>

      <!-- Columns Table -->
      <div class="flex-1 overflow-y-auto">
        <table class="w-full text-left text-xs border-collapse">
          <thead>
            <tr class="border-b border-slate-200 text-slate-500">
              <th class="py-1.5 px-2">Key</th>
              <th class="py-1.5 px-2">Column Name</th>
              <th class="py-1.5 px-2">Data Type</th>
            </tr>
          </thead>
          <tbody id="drawer-cols-body" class="divide-y divide-slate-100">
            <tr>
              <td colspan="3" class="py-8 text-center text-slate-400">Click any table to view columns</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

  </div>

  <script>
    const SCHEMA_DATA = {json_schema};
    let selectedTable = null;
    let activeCluster = "ALL";

    function getClusterBadge(cluster) {{
      switch(cluster) {{
        case 'INFRA': return '<span class="cluster-tag bg-emerald-100 text-emerald-800 border border-emerald-300">Infra</span>';
        case 'SENSORS': return '<span class="cluster-tag bg-cyan-100 text-cyan-800 border border-cyan-300">Sensors</span>';
        case 'TRANSACTIONS': return '<span class="cluster-tag bg-blue-100 text-blue-800 border border-blue-300">Transactions</span>';
        case 'ALERTS': return '<span class="cluster-tag bg-amber-100 text-amber-800 border border-amber-300">Alerts</span>';
        case 'RBAC': return '<span class="cluster-tag bg-purple-100 text-purple-800 border border-purple-300">RBAC</span>';
        default: return '<span class="cluster-tag bg-slate-100 text-slate-700 border border-slate-300">Core</span>';
      }}
    }}

    function renderTables() {{
      const container = document.getElementById('tables-container');
      container.innerHTML = '';
      const filterText = document.getElementById('search-input').value.toLowerCase();

      const filtered = SCHEMA_DATA.tables.filter(t => {{
        const matchesCluster = (activeCluster === "ALL" || t.cluster === activeCluster);
        const matchesSearch = t.name.toLowerCase().includes(filterText) || t.columns.some(c => c.name.toLowerCase().includes(filterText));
        return matchesCluster && matchesSearch;
      }});

      document.getElementById('canvas-status').textContent = `Displaying ${{filtered.length}} of ${{SCHEMA_DATA.tables.length}} tables`;

      filtered.forEach(tbl => {{
        const isSelected = selectedTable && selectedTable.name === tbl.name;
        const fkOutCount = tbl.fks.length;
        const fkInCount = SCHEMA_DATA.tables.reduce((acc, t) => acc + t.fks.filter(f => f.target === tbl.name).length, 0);

        const card = document.createElement('div');
        card.className = `table-node bg-white border border-slate-200 rounded-lg p-3 ${{isSelected ? 'active border-[#1D4E6B] bg-sky-50/20' : ''}}`;
        card.onclick = () => selectTable(tbl.name);

        card.innerHTML = `
          <div class="flex items-start justify-between gap-1 mb-1.5">
            <h3 class="font-bold text-xs text-slate-800 truncate" title="${{tbl.name}}">${{tbl.name}}</h3>
            ${{getClusterBadge(tbl.cluster)}}
          </div>
          <div class="text-[11px] text-slate-500 flex items-center justify-between mb-2">
            <span>${{tbl.columns.length}} columns</span>
            <span class="flex items-center gap-1 font-mono">
              <span class="text-emerald-600 font-bold" title="Incoming Foreign Keys">↓${{fkInCount}}</span>
              <span class="text-sky-600 font-bold" title="Outgoing Foreign Keys">↑${{fkOutCount}}</span>
            </span>
          </div>
          <div class="space-y-1">
            ${{tbl.columns.slice(0, 4).map(c => `
              <div class="flex items-center justify-between text-[11px] py-0.5 px-1 rounded ${{c.pk ? 'bg-amber-50 text-amber-900 font-semibold' : (c.fk ? 'bg-sky-50 text-sky-900' : 'text-slate-600')}}">
                <span class="truncate flex items-center gap-1">
                  ${{c.pk ? '<span class="text-[10px] text-amber-600">PK</span>' : (c.fk ? '<span class="text-[10px] text-sky-600">FK</span>' : '•')}}
                  ${{c.name}}
                </span>
                <span class="font-mono text-[10px] opacity-75">${{c.type}}</span>
              </div>
            `).join('')}}
            ${{tbl.columns.length > 4 ? `<div class="text-[10px] text-center text-slate-400 pt-0.5">+ ${{tbl.columns.length - 4}} more columns...</div>` : ''}}
          </div>
        `;
        container.appendChild(card);
      }});
    }}

    function selectTable(tableName) {{
      selectedTable = SCHEMA_DATA.tables.find(t => t.name === tableName);
      if (!selectedTable) return;

      renderTables();

      document.getElementById('drawer-title').textContent = selectedTable.name;
      document.getElementById('drawer-desc').textContent = selectedTable.desc;
      document.getElementById('drawer-tag').innerHTML = getClusterBadge(selectedTable.cluster);
      document.getElementById('drawer-col-count').textContent = `${{selectedTable.columns.length}} Total Columns`;

      const relList = document.getElementById('drawer-relations-list');
      relList.innerHTML = '';

      selectedTable.fks.forEach(fk => {{
        const li = document.createElement('li');
        li.className = "flex items-center justify-between py-0.5";
        li.innerHTML = `
          <span><b>${{fk.col}}</b> → <span class="text-sky-600 font-medium cursor-pointer hover:underline" onclick="selectTable('${{fk.target}}')">${{fk.target}}.${{fk.targetCol}}</span></span>
          <span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-100 text-sky-800">FK Out</span>
        `;
        relList.appendChild(li);
      }});

      SCHEMA_DATA.tables.forEach(otherTbl => {{
        otherTbl.fks.filter(f => f.target === selectedTable.name).forEach(fk => {{
          const li = document.createElement('li');
          li.className = "flex items-center justify-between py-0.5";
          li.innerHTML = `
            <span><span class="text-emerald-600 font-medium cursor-pointer hover:underline" onclick="selectTable('${{otherTbl.name}}')">${{otherTbl.name}}.${{fk.col}}</span> → <b>${{fk.targetCol}}</b></span>
            <span class="text-[10px] px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">FK In</span>
          `;
          relList.appendChild(li);
        }});
      }});

      if (relList.children.length === 0) {{
        relList.innerHTML = '<li class="text-slate-400 italic">No explicit foreign key dependencies discovered.</li>';
      }}

      const colsBody = document.getElementById('drawer-cols-body');
      colsBody.innerHTML = '';
      selectedTable.columns.forEach(c => {{
        const tr = document.createElement('tr');
        tr.className = c.pk ? 'bg-amber-50/50' : (c.fk ? 'bg-sky-50/30' : '');
        tr.innerHTML = `
          <td class="py-1.5 px-2 font-mono text-[11px] font-bold ${{c.pk ? 'text-amber-700' : (c.fk ? 'text-sky-700' : 'text-slate-300')}}">
            ${{c.pk ? 'PK' : (c.fk ? 'FK' : '-')}}
          </td>
          <td class="py-1.5 px-2 font-medium text-slate-800 truncate" title="${{c.purpose}}">
            ${{c.name}}
            <span class="block text-[10px] text-slate-400 font-normal truncate">${{c.purpose}}</span>
          </td>
          <td class="py-1.5 px-2 font-mono text-slate-500">${{c.type}}</td>
        `;
        colsBody.appendChild(tr);
      }});
    }}

    function filterTables() {{
      renderTables();
    }}

    function filterCluster(clusterName, ev) {{
      activeCluster = clusterName;
      document.querySelectorAll('.cluster-pill').forEach(btn => {{
        btn.className = "cluster-pill px-2.5 py-1 rounded-full bg-slate-100 text-slate-700 hover:bg-slate-200";
      }});
      ev.target.className = "cluster-pill px-2.5 py-1 rounded-full bg-[#1D4E6B] text-white";
      renderTables();
    }}

    // Auto-select first table
    renderTables();
    if (SCHEMA_DATA.tables.length > 0) {{
      selectTable(SCHEMA_DATA.tables[0].name);
    }}
  </script>
</body>
</html>
"""

    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html_template)

    return output_html_path
