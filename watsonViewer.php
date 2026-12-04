<?php 
    if (isset($_GET['action'])) {
        if ($_GET['action'] === 'get_files') {
            $watson_dir = '/var/www/html/chatbot/Watson/history';
            $roleplay_dir = '/var/www/html/chatbot/rolePlay/history';
            
            function getJsonFiles($dir, $prefix) {
                $result = [];
                if (is_dir($dir)) {
                    $files = scandir($dir);
                    foreach ($files as $file) {
                        if (strtolower(pathinfo($file, PATHINFO_EXTENSION)) === 'json') {
                            $result[] = ['path' => $dir . '/' . $file, 'label' => $prefix . ' ' . $file];
                        }
                    }
                }
                return $result;
            }

            $history_files = array_merge(getJsonFiles($watson_dir, '[Watson]'), getJsonFiles($roleplay_dir, '[RolePlay]'));
            header('Content-Type: application/json');
            echo json_encode($history_files);
            exit;
        }

        if ($_GET['action'] === 'get_session_ids') {
            $filepath = $_GET['file'];
            if (strpos($filepath, '/var/www/html/chatbot/') === 0 && file_exists($filepath)) {
                $content = file_get_contents($filepath);
                $json = json_decode($content, true);
                if (is_array($json)) {
                    if (array_keys($json) !== range(0, count($json) - 1)) {
                        echo json_encode(array_keys($json));
                        exit;
                    }
                }
            }
            echo json_encode([]);
            exit;
        }
    }

    if(isset($_GET['uid'])){
        $current_uid = $_GET['uid'];
    } else {
        $current_uid = 'ceiguest1';
    }
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="icon" href="data:,">
    <title>🎓 Watson Metacognitive Sequential Analytics</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <style>
        body { height: 100vh; overflow: hidden; display: flex; flex-direction: column; background-color: #121212; color: #fff; }
        #main-container { flex: 1; display: flex; overflow: hidden; }
        #sidebar { width: 380px; background: #1e1e1e; border-right: 1px solid #333; padding: 20px; overflow-y: auto; display: flex; flex-direction: column; gap: 15px; }
        
        #network-wrapper { flex: 1; position: relative; display: flex; background: #0a0a0a; }
        #network { flex: 1; }
        
        #floating-controls {
            position: absolute;
            top: 20px;
            right: 20px;
            z-index: 1000;
            background: rgba(30, 30, 30, 0.85);
            padding: 15px 20px;
            border-radius: 12px;
            border: 1px solid #555;
            box-shadow: 0 8px 16px rgba(0,0,0,0.5);
            backdrop-filter: blur(8px);
            display: none; 
            flex-direction: column;
            gap: 10px;
        }

        /* 💡 完美修復 Hover 提示框：強制限制寬度並自動換行，解決文字被切斷問題 */
        div.vis-tooltip {
            position: absolute;
            max-width: 380px;             
            white-space: pre-wrap;        
            word-wrap: break-word;        
            background-color: rgba(30, 30, 30, 0.98);
            color: #fff;
            border: 1px solid #3B82F6;
            border-radius: 8px;
            padding: 14px;
            font-size: 0.9rem;
            line-height: 1.5;
            box-shadow: 0 6px 16px rgba(0,0,0,0.6);
            z-index: 9999;
        }

        .param-group { border-bottom: 1px solid #333; padding-bottom: 15px; margin-bottom: 10px; }
        .param-label { font-weight: 600; font-size: 0.85rem; color: #ccc; cursor: pointer; }
        .param-value { color: #0d6efd; font-weight: bold; }
        input[type="range"] { width: 100%; }
        #loading-overlay { position: absolute; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.85); display: none; justify-content: center; align-items: center; z-index: 1000; flex-direction: column; text-align: center; }
        #loading-subtext { font-size: 0.9rem; color: #adb5bd; margin-top: 8px; }
        
        .term-explanation { font-size: 0.8rem; background: #2a2a2a; padding: 10px; border-radius: 6px; }
        .term-explanation ul { padding-left: 1rem; margin-bottom: 0.5rem; }
        .term-explanation li { margin-bottom: 3px; }
        .source-box { background: #252525; padding: 10px; border-radius: 6px; border: 1px solid #333; }
    </style>
</head>
<body>

    <nav class="navbar navbar-dark bg-dark px-3 border-bottom border-secondary">
        <span class="navbar-brand mb-0 h1">🎓 Cognitive Path Analytics (SRL)</span>
        <span class="text-light small" id="stats">Nodes: 0 | Edges: 0</span>
    </nav>

    <div id="main-container">
        <div id="sidebar">
            <div class="param-group">
                <div class="text-uppercase small text-muted mb-2 fw-bold">Data Source Selection</div>
                
                <div class="source-box">
                    <div class="form-check mb-2">
                        <input class="form-check-input" type="radio" name="source_mode" id="src_server" value="server" checked>
                        <label class="form-check-label param-label" for="src_server">
                            📂 Server History File
                        </label>
                    </div>
                    <select class="form-select form-select-sm mb-3 bg-dark text-light border-secondary" id="serverHistoryFile">
                        <option value="">⏳ Loading server files... Please wait</option>
                    </select>

                    <hr class="border-secondary my-2">

                    <div class="form-check mb-2">
                        <input class="form-check-input" type="radio" name="source_mode" id="src_local" value="local">
                        <label class="form-check-label param-label" for="src_local">
                            💻 Upload Local JSON File(s)
                        </label>
                    </div>
                    <input class="form-control form-control-sm mb-3 bg-dark text-light border-secondary" type="file" id="jsonFile" accept=".json" multiple>

                    <hr class="border-secondary my-2">

                    <div class="form-check">
                        <input class="form-check-input" type="radio" name="source_mode" id="src_all" value="all">
                        <label class="form-check-label param-label text-warning" for="src_all">
                            ⚡ Auto-Analyze All Server Files
                        </label>
                    </div>
                </div>
            </div>

            <div class="param-group">
                <div class="text-uppercase small text-muted mb-2 fw-bold">Select Analysis Engine</div>
                <button class="btn btn-primary btn-sm w-100 mb-2" onclick="runAnalysis('pdev6800')">
                    📚 1. PDEV6800 Concept Layer Map
                </button>
                <button class="btn btn-info btn-sm w-100 mb-2 text-dark fw-bold" onclick="runAnalysis('general')">
                    🌐 2. Dynamic Topic Clusters
                </button>
                <button class="btn btn-success btn-sm w-100 mb-3" onclick="runAnalysis('path')">
                    🔄 3. SRL Path & Diagnostic Flow
                </button>

                <div class="text-uppercase small text-muted mb-2 fw-bold">Visualization Control</div>
                
                <label class="param-label d-flex justify-content-between">Topic Clusters <span id="val_cluster" class="param-value">5</span></label>
                <input type="range" class="form-range mb-2" id="cluster_count" min="2" max="10" step="1" value="5">

                <label class="param-label d-flex justify-content-between">Merge Iteration Limit <span id="val_iter" class="param-value">5</span></label>
                <input type="range" class="form-range mb-2" id="iter_count" min="2" max="10" step="1" value="5">

                <label class="param-label d-flex justify-content-between">Path Step Window <span id="val_nturn" class="param-value">4</span></label>
                <input type="range" class="form-range mb-2" id="n_turn" min="0" max="10" step="1" value="4">
                
                <label class="param-label d-flex justify-content-between">Node Spacing <span id="val_dist" class="param-value">1.2</span></label>
                <input type="range" class="form-range" id="node_dist" min="0.5" max="2.5" step="0.1" value="1.2">
            </div>
            
        </div>
        
        <div id="network-wrapper">
            <div id="floating-controls">
                <div class="text-warning fw-bold mb-1" style="font-size: 1.1rem;">
                    <i class="fas fa-filter"></i> 🔍 Path Filters & Sorting
                </div>
                <select id="diag_filter" class="form-select bg-dark text-light border-secondary">
                    <option value="All">All Diagnostics</option>
                    <option value="Mastery">🌟 Self-Regulation Mastery</option>
                    <option value="Autonomy">🔄 Adapting to Autonomy</option>
                    <option value="Struggle">⚠️ Initial Struggle</option>
                    <option value="Unclassified">📂 Unclassified (Normal)</option>
                </select>
                <select id="path_sort" class="form-select bg-dark text-light border-secondary">
                    <option value="chronological">Sort: Chronological (Default)</option>
                    <option value="length_desc">Sort: Path Length (Long to Short)</option>
                    <option value="length_asc">Sort: Path Length (Short to Long)</option>
                </select>
            </div>
            
            <div id="network"></div>
        </div>
    </div>

    <div id="loading-overlay">
        <div class="spinner-border text-primary mb-3" style="width: 3rem; height: 3rem;"></div>
        <h4 class="fw-bold text-light" id="loading-text">Processing Analysis...</h4>
        <div id="loading-subtext">This may take a while depending on the data size.</div>
    </div>

<script>
    const currentUid = "<?php echo $current_uid; ?>";
    let network = null;
    let rawGraphData = { nodes: [], edges: [] };
    let currentMode = 'pdev6800';

    function wrapText(str, max) {
        if (!str) return "";
        let res = '';
        while (str.length > max) {
            let splitIndex = str.lastIndexOf(' ', max);
            if (splitIndex === -1 || splitIndex === 0) splitIndex = max;
            res += str.substring(0, splitIndex).trim() + '\n';
            str = str.substring(splitIndex).trim();
        }
        res += str;
        
        let lines = res.split('\n');
        if (lines.length > 4) {
            return lines.slice(0, 4).join('\n') + '...';
        }
        return res;
    }

    // 文字淨化器
    function decodeAndCleanHTML(html) {
        if (!html) return "";
        let text = html.replace(/<br\s*[\/]?>/gi, "\n");
        let txt = document.createElement("textarea");
        txt.innerHTML = text;
        let decoded = txt.value;
        return decoded.replace(/<\/?[^>]+(>|$)/g, ""); // 清除多餘 HTML 標籤
    }
	
    function loadSavedSettings() {
        ['cluster_count', 'iter_count', 'n_turn', 'node_dist'].forEach(id => {
            let savedValue = localStorage.getItem('watsonViewer_' + id);
            if (savedValue !== null) {
                document.getElementById(id).value = savedValue;
                
                if (id === 'cluster_count') document.getElementById('val_cluster').innerText = savedValue;
                if (id === 'iter_count') document.getElementById('val_iter').innerText = savedValue;
                if (id === 'node_dist') document.getElementById('val_dist').innerText = savedValue;
                if (id === 'n_turn') document.getElementById('val_nturn').innerText = savedValue === "0" ? "Unlimited" : savedValue;
            }
        });
    }
	
    document.addEventListener("DOMContentLoaded", async () => {
		loadSavedSettings();
		
        const dropdown = document.getElementById('serverHistoryFile');
        try {
            const response = await fetch('watsonViewer.php?action=get_files');
            const files = await response.json();
            
            dropdown.innerHTML = '<option value="">-- Select an existing JSON file --</option>';
            files.forEach(file => {
                const option = document.createElement('option');
                option.value = file.path;
                option.textContent = file.label;
                dropdown.appendChild(option);
            });
        } catch (error) {
            console.error("Failed to fetch history files", error);
            dropdown.innerHTML = '<option value="">❌ Failed to load server files</option>';
        }
		
		document.getElementById('serverHistoryFile').addEventListener('click', () => {
            document.getElementById('src_server').checked = true;
        });
        document.getElementById('jsonFile').addEventListener('click', () => {
            document.getElementById('src_local').checked = true;
        });
		
        ['cluster_count', 'iter_count', 'n_turn', 'node_dist'].forEach(id => {
            document.getElementById(id).addEventListener('change', (e) => {
                localStorage.setItem('watsonViewer_' + id, e.target.value);
            });
        });
        
        ['diag_filter', 'path_sort'].forEach(id => {
            document.getElementById(id).addEventListener('change', () => {
                if(rawGraphData.nodes.length > 0) updateVisualization();
            });
        });
    });

    async function runAnalysis(mode) {
        if(mode) {
            currentMode = mode;
            document.getElementById('floating-controls').style.display = (currentMode === 'path') ? 'flex' : 'none';
        }
        
        const sourceMode = document.querySelector('input[name="source_mode"]:checked').value;
        const fileInput = document.getElementById('jsonFile');
        const serverHistorySelect = document.getElementById('serverHistoryFile');

        let tasks = []; 

        if (sourceMode === 'all') {
            const res = await fetch('watsonViewer.php?action=get_files');
            const files = await res.json();
            for (let f of files) {
                const sessRes = await fetch('watsonViewer.php?action=get_session_ids&file=' + encodeURIComponent(f.path));
                const sIds = await sessRes.json();
                tasks.push({ type: 'server', path: f.path, name: f.label.replace(/\[.*?\]\s*/, ''), sessionIds: sIds });
            }
        } else if (sourceMode === 'local') {
            if (fileInput.files.length === 0) {
                alert("Please select at least one local JSON file!");
                return;
            }
            for (let i = 0; i < fileInput.files.length; i++) {
                let originalFile = fileInput.files[i];
                let text = await originalFile.text(); 
                let sIds = [];
                try {
                    let data = JSON.parse(text);
                    if (!Array.isArray(data)) sIds = Object.keys(data);
                } catch(e){}
                
                let safeFile = new File([text], originalFile.name, { type: originalFile.type });
                tasks.push({ type: 'local', file: safeFile, name: originalFile.name, sessionIds: sIds });
            }
        } else if (sourceMode === 'server') {
            if (!serverHistorySelect.value) {
                alert("Please select a file from the server history dropdown!");
                return;
            }
            const selectedPath = serverHistorySelect.value;
            const selectedName = serverHistorySelect.options[serverHistorySelect.selectedIndex].text.replace(/\[.*?\]\s*/, '');
            const sessRes = await fetch('watsonViewer.php?action=get_session_ids&file=' + encodeURIComponent(selectedPath));
            const sIds = await sessRes.json();
            tasks.push({ type: 'server', path: selectedPath, name: selectedName, sessionIds: sIds });
        }

        toggleLoading(true, `Executing ${currentMode.toUpperCase()} Analysis...`, `Processing ${tasks.length} file(s) individually...`);

        let endpoint = '/watson/api/ontology/pdev6800-concept';
        if (currentMode === 'general') endpoint = '/watson/api/ontology/general-concept';
        else if (currentMode === 'path') endpoint = '/watson/api/ontology/path-flow'; 

        let globalNodes = [];
        let globalEdges = [];
        let totalStats = { nodes: 0, relations: 0 };

        for (let tIdx = 0; tIdx < tasks.length; tIdx++) {
            let task = tasks[tIdx];
            const formData = new FormData();
            formData.append("N_TURN_SIZE", document.getElementById('n_turn').value);
            formData.append("CLUSTER_COUNT", document.getElementById('cluster_count').value);
            formData.append("ITERATION_LIMIT", document.getElementById('iter_count').value);
            formData.append("UID", currentUid);
            
            if (task.type === 'local') {
                formData.append("file", task.file);
            } else {
                formData.append("server_filepath", task.path);
            }

            try {
                const response = await fetch(endpoint, { method: 'POST', body: formData });
                const contentType = response.headers.get("content-type");
                if (!response.ok || !contentType || !contentType.includes("application/json")) {
                    continue;
                }
                
				const result = await response.json();
				
                if(!result.error && result.data && result.data.graph) {
                    let g = result.data.graph;
                    let fSlug = `file_${tIdx}`;
                    
                    let idMap = {};
                    g.nodes.forEach(n => idMap[n.id] = `${fSlug}_${n.id}`);

                    g.nodes.forEach(n => {
                        let oldId = n.id;
                        n.id = idMap[oldId];
                        n._oldId = oldId;
                        n._file = task.name;
                        n._fSlug = fSlug;
                        
                        // Parse path_step_{slug}_{s_idx} and msg_{slug}_{s_idx}_{m_idx} accurately
                        let s_idx = 0;
                        let m_idx = 0;
                        let pathKey = null;
                        let stepMatch = oldId.match(/^path_step_(.+)_(\d+)$/) || oldId.match(/^path_step_(\d+)$/);
                        let msgMatch = oldId.match(/^msg_(.+)_(\d+)_(\d+)$/) || oldId.match(/^msg_(\d+)_(\d+)$/);

                        if (stepMatch) {
                            if (stepMatch.length === 3) {
                                s_idx = parseInt(stepMatch[2], 10);
                                pathKey = `${stepMatch[1]}_${stepMatch[2]}`;
                            } else {
                                s_idx = parseInt(stepMatch[1], 10);
                                pathKey = `default_${stepMatch[1]}`;
                            }
                        } else if (msgMatch) {
                            if (msgMatch.length === 4) {
                                s_idx = parseInt(msgMatch[2], 10);
                                m_idx = parseInt(msgMatch[3], 10);
                                pathKey = `${msgMatch[1]}_${msgMatch[2]}`;
                            } else {
                                s_idx = parseInt(msgMatch[1], 10);
                                m_idx = parseInt(msgMatch[2], 10);
                                pathKey = `default_${msgMatch[1]}`;
                            }
                        }

                        n._s_idx = s_idx;
                        n._m_idx = m_idx;
                        n._pathKey = pathKey;
                        
                        let realSessionId = (task.sessionIds && task.sessionIds[s_idx]) ? task.sessionIds[s_idx] : `Path ${s_idx + 1}`;
                        if (!n.session_id || n.session_id.includes("Unknown")) {
                            n.session_id = realSessionId;
                        }

                        let rawText = n.text || n.title || (n.label ? n.label.replace(/^[👤🤖📂]\s*(\[.*?\])?\n?/, '') : '');
                        let cleanedText = decodeAndCleanHTML(rawText); 
                        let dispText = wrapText(cleanedText, 32); 

                        // Format box node labels consistently across all modes
                        if (n.group === 'user') {
                            let tagHeader = "";
                            if (currentMode === 'pdev6800' || currentMode === 'general') {
                                let taxKey = n.taxonomy_key;
                                if (!taxKey && n.label) {
                                    let lblMatch = n.label.match(/\[(.*?)\]/);
                                    if (lblMatch) taxKey = lblMatch[1];
                                }
                                if (taxKey && !taxKey.includes("Unidentified")) {
                                    tagHeader = `<b>[Bloom: ${taxKey}]</b>\n`;
                                }
                            } else if (currentMode === 'path') {
                                if (n.srl && !n.srl.includes("Unidentified")) {
                                    let icon = n.srl.includes("Forethought") ? "🚀" : n.srl.includes("Performance") ? "⚙️" : "🔍";
                                    tagHeader = `<b>[SRL: ${icon} ${n.srl}]</b>\n`;
                                }
                            }
                            n.label = tagHeader ? `👤\n${tagHeader}${dispText}` : `👤\n${dispText}`;
                            n.title = tagHeader ? `[Student]\n${tagHeader.replace(/<\/?b>/g, '')}\n${cleanedText}` : `[Student]\n\n${cleanedText}`;
                        } else if (n.group === 'bot') {
                            n.label = `🤖\n${dispText}`;
                            n.title = `[Mr. Watson]\n\n${cleanedText}`;
                        } else if (n.group === 'cluster' || oldId.includes('path_step_')) {
                            n.label = n.session_id; 
                            n.title = `File: ${task.name}\nSession ID: ${n.session_id}`;
                        }

                        globalNodes.push(n);
                    });

                    g.edges.forEach(e => {
                        let newFrom = idMap[e.from];
                        let newTo = idMap[e.to];
                        if (newFrom && newTo) {
                            globalEdges.push({ from: newFrom, to: newTo, width: e.width || 1 });
                        }
                    });

                    totalStats.nodes += result.data.stats.nodes;
                    totalStats.relations += result.data.stats.relations;
                }
            } catch (err) {
                console.error("Error processing task", task.name, err);
            }
        }

        rawGraphData = { nodes: globalNodes, edges: globalEdges };
        document.getElementById('stats').innerText = `Nodes: ${totalStats.nodes} | Edges: ${totalStats.relations} | Files: ${tasks.length}`;
        
        updateVisualization();
        toggleLoading(false);
    }

    function updateVisualization() {
        const container = document.getElementById('network');
        if (!rawGraphData.nodes.length) return;

        let finalNodes = [];
        let finalEdges = []; 
        let addedNodeIds = new Set();
        let addedEdgeKeys = new Set();
        
        let diagFilter = document.getElementById('diag_filter') ? document.getElementById('diag_filter').value : "All";
        let pathSort = document.getElementById('path_sort') ? document.getElementById('path_sort').value : "chronological";

        function addNode(nObj, levelOverride) {
            if (!addedNodeIds.has(nObj.id)) {
                let isBoxNode = (nObj.group === 'user' || nObj.group === 'bot');
                let cleanNode = {
                    id: nObj.id,
                    label: nObj.label,
                    group: nObj.group
                };
                let lvl = levelOverride !== undefined ? levelOverride : nObj.level;
                if (lvl !== undefined && lvl !== null) cleanNode.level = lvl;
                if (nObj.title !== undefined && nObj.title !== null) cleanNode.title = nObj.title;
                if (nObj.color !== undefined && nObj.color !== null) cleanNode.color = nObj.color;
                if (nObj.font !== undefined && nObj.font !== null) cleanNode.font = nObj.font;
                if (nObj.margin !== undefined && nObj.margin !== null) cleanNode.margin = nObj.margin;
                if (typeof nObj.borderWidth === 'number') cleanNode.borderWidth = nObj.borderWidth;
                if (nObj.customTopLabel) cleanNode.customTopLabel = nObj.customTopLabel;

                // Let user/bot nodes inherit unified box shape & widthConstraint from groups
                if (!isBoxNode) {
                    if (nObj.shape !== undefined && nObj.shape !== null) cleanNode.shape = nObj.shape;
                    if (typeof nObj.size === 'number') cleanNode.size = nObj.size;
                }
                finalNodes.push(cleanNode);
                addedNodeIds.add(nObj.id);
            }
        }

        function addEdge(fromId, toId, width = 1.5, arrows = 'to') {
            if (!fromId || !toId || fromId === toId) return;
            let key = `${fromId}-->${toId}`;
            if (!addedEdgeKeys.has(key)) {
                finalEdges.push({ from: fromId, to: toId, arrows: arrows, width: width });
                addedEdgeKeys.add(key);
            }
        }

        let fileSlugs = [...new Set(rawGraphData.nodes.map(n => n._fSlug).filter(Boolean))];

        if (currentMode === 'pdev6800' || currentMode === 'general') {
            fileSlugs.forEach((fSlug) => {
                let fileNodes = rawGraphData.nodes.filter(n => n._fSlug === fSlug);
                if (!fileNodes.length) return;
                let fName = fileNodes[0]._file || fSlug;
                let starId = `star_${fSlug}`;
                addNode({ id: starId, label: fName, group: 'root', size: 35, shape: 'star' }, 0);

                let userNodes = fileNodes.filter(n => n.group === 'user');
                let botNodes = fileNodes.filter(n => n.group === 'bot');
                let userById = new Map(userNodes.map(u => [u.id, u]));
                let nodeById = new Map(fileNodes.map(n => [n.id, n]));

                let categoryUsage = {};
                rawGraphData.edges.forEach(edge => {
                    let targetUser = userById.get(edge.to);
                    if (targetUser) {
                        let catNode = nodeById.get(edge.from);
                        if (catNode && (catNode.group === 'category' || catNode.group === 'root')) {
                            let cName = catNode.group === 'root'
                                ? "Others"
                                : (catNode.text || (catNode.label || "").replace('📂 ', '').trim());
                            if (!cName || cName.includes("Unknown") || cName.includes("History")) cName = "Others";
                            if (!categoryUsage[cName]) categoryUsage[cName] = [];
                            if (!categoryUsage[cName].some(u => u.id === targetUser.id)) {
                                categoryUsage[cName].push(targetUser);
                            }
                        }
                    }
                });

                let assignedUserIds = new Set();
                for (let cName in categoryUsage) {
                    let safeName = cName.replace(/[^a-zA-Z0-9_]/g, '_') || 'cat';
                    let catId = `cat_${fSlug}_${safeName}`;
                    addNode({ id: catId, label: `📂 ${cName}`, group: 'category', size: 28, shape: 'ellipse' }, 1);
                    addEdge(starId, catId, 2);
                    categoryUsage[cName].forEach(uNode => {
                        addNode(uNode, 2);
                        assignedUserIds.add(uNode.id);
                        addEdge(catId, uNode.id, 1.5);
                    });
                }

                let unassignedUsers = userNodes.filter(u => !assignedUserIds.has(u.id));
                if (unassignedUsers.length > 0) {
                    let othersId = `cat_${fSlug}_Others`;
                    addNode({ id: othersId, label: '📂 Others', group: 'category', size: 28, shape: 'ellipse' }, 1);
                    addEdge(starId, othersId, 2);
                    unassignedUsers.forEach(uNode => {
                        addNode(uNode, 2);
                        addEdge(othersId, uNode.id, 1.5);
                    });
                }

                botNodes.forEach(bNode => {
                    let parentEdges = rawGraphData.edges.filter(e => e.to === bNode.id && userById.has(e.from));
                    if (parentEdges.length > 0) {
                        addNode(bNode, 3);
                        parentEdges.forEach(e => addEdge(e.from, bNode.id, 1.5));
                    }
                });
            });

        } else if (currentMode === 'path') {
            fileSlugs.forEach((fSlug) => {
                let fileNodes = rawGraphData.nodes.filter(n => n._fSlug === fSlug);
                if (!fileNodes.length) return;
                let fName = fileNodes[0]._file || fSlug;
                let starId = `star_${fSlug}`;
                addNode({ id: starId, label: fName, group: 'root', size: 35, shape: 'star' }, 0);

                let sessionPaths = {};
                let fileNodeIds = new Set(fileNodes.map(n => n.id));
                let nodeById = new Map(fileNodes.map(n => [n.id, n]));

                // Primary: group by parsed _pathKey (sessionSlug + step index)
                fileNodes.forEach(node => {
                    let key = node._pathKey !== null && node._pathKey !== undefined
                        ? node._pathKey
                        : `step_${node._s_idx}`;
                    if (!sessionPaths[key]) {
                        sessionPaths[key] = { pathNode: null, msgs: [], s_idx: node._s_idx || 0 };
                    }

                    if (node.group === 'cluster' || (node._oldId && node._oldId.includes('path_step_'))) {
                        sessionPaths[key].pathNode = node;
                        sessionPaths[key].s_idx = node._s_idx || 0;
                    } else if (node.group === 'user' || node.group === 'bot') {
                        sessionPaths[key].msgs.push({ node: node, m_idx: node._m_idx || 0 });
                    }
                });

                // Fallback: if any pathNode has no msgs matched by ID pattern, trace outgoing edges
                let adj = new Map();
                rawGraphData.edges.forEach(e => {
                    if (fileNodeIds.has(e.from) && fileNodeIds.has(e.to)) {
                        if (!adj.has(e.from)) adj.set(e.from, []);
                        adj.get(e.from).push(e.to);
                    }
                });

                Object.values(sessionPaths).forEach(p => {
                    if (p.pathNode && p.msgs.length === 0) {
                        let visited = new Set([p.pathNode.id]);
                        let queue = (adj.get(p.pathNode.id) || []).filter(id => {
                            let target = nodeById.get(id);
                            return target && (target.group === 'user' || target.group === 'bot');
                        });
                        let order = 0;
                        while (queue.length > 0) {
                            let currId = queue.shift();
                            if (visited.has(currId)) continue;
                            visited.add(currId);
                            let currNode = nodeById.get(currId);
                            if (currNode && (currNode.group === 'user' || currNode.group === 'bot')) {
                                p.msgs.push({ node: currNode, m_idx: order++ });
                                (adj.get(currId) || []).forEach(nextId => {
                                    if (!visited.has(nextId)) queue.push(nextId);
                                });
                            }
                        }
                    }
                });
                
                let sessionArray = [];
                Object.keys(sessionPaths).forEach(pathKey => {
                    let p = sessionPaths[pathKey];
                    if (!p.pathNode) return;
                    
                    p.msgs.sort((a, b) => a.m_idx - b.m_idx); 
                    
                    let rawSrls = p.msgs.map(m => {
                        return m.node.srl ? m.node.srl.replace(/.*?((Forethought)|(Performance)|(Reflection)).*/, "$1") : "";
                    }).filter(s => s === "Forethought" || s === "Performance" || s === "Reflection");
                    
                    let simplified = [];
                    let consecutiveCounts = {};
                    let current = "";
                    let count = 0;
                    
                    rawSrls.forEach(s => {
                        if (s !== current) {
                            if (current !== "") {
                                simplified.push(current);
                                if (!consecutiveCounts[current] || count > consecutiveCounts[current]) consecutiveCounts[current] = count;
                            }
                            current = s;
                            count = 1;
                        } else {
                            count++;
                        }
                    });
                    if (current !== "") {
                        simplified.push(current);
                        if (!consecutiveCounts[current] || count > consecutiveCounts[current]) consecutiveCounts[current] = count;
                    }
                    
                    let simpStr = simplified.join(" -> ");
                    let diagnostic = "Unclassified";
                    let diagIcon = "📂";
                    let diagColor = "#F59E0B"; 
                    
                    if (simpStr.includes("Forethought -> Performance -> Reflection")) {
                        diagnostic = "Mastery";
                        diagIcon = "🌟";
                        diagColor = "#10B981"; 
                    } else if (simpStr.includes("Performance -> Forethought") && !simpStr.includes("Reflection")) {
                        diagnostic = "Autonomy";
                        diagIcon = "🔄";
                        diagColor = "#3B82F6"; 
                    } else if ((consecutiveCounts["Performance"] >= 2) || (consecutiveCounts["Forethought"] >= 2)) {
                        diagnostic = "Struggle";
                        diagIcon = "⚠";
                        diagColor = "#EF4444"; 
                    }
                    
                    p.diagnostic = diagnostic;
                    p.length = p.msgs.length;
                    p.diagIcon = diagIcon;
                    p.diagColor = diagColor;
                    
                    sessionArray.push({ s_idx: p.s_idx, pathKey: pathKey, data: p });
                });
                
                if (diagFilter !== "All") {
                    sessionArray = sessionArray.filter(item => item.data.diagnostic === diagFilter);
                }
                
                if (pathSort === "length_desc") {
                    sessionArray.sort((a, b) => b.data.length - a.data.length);
                } else if (pathSort === "length_asc") {
                    sessionArray.sort((a, b) => a.data.length - b.data.length);
                } else {
                    sessionArray.sort((a, b) => a.s_idx - b.s_idx);
                }

                sessionArray.forEach(item => {
                    let p = item.data;
                    let originalLabel = p.pathNode.session_id || p.pathNode.label || p.pathNode.id || "";
                    
                    if (p.diagnostic !== "Unclassified") {
                        p.pathNode.size = 26; 
                        p.pathNode.borderWidth = 3;
                        p.pathNode.color = { background: p.diagColor, border: '#FFF' };
                        p.pathNode.customTopLabel = `${p.diagIcon} ${p.diagnostic.toUpperCase()}`; 
                    } else {
                        p.pathNode.size = 20;
                        p.pathNode.borderWidth = 2;
                        p.pathNode.color = { background: p.diagColor, border: '#FFF' };
                        p.pathNode.customTopLabel = null; 
                    }
                    
                    p.pathNode.shape = 'diamond'; 
                    p.pathNode.label = `${originalLabel.replace('📂 ', '')}`;        
                    p.pathNode.font = { size: 12, color: '#CCCCCC' };
                    
                    addNode(p.pathNode, 1);
                    addEdge(starId, p.pathNode.id, 2);
                    
                    if (p.msgs.length > 0) {
                        addEdge(p.pathNode.id, p.msgs[0].node.id, 2);
                        for (let i = 0; i < p.msgs.length; i++) {
                            addNode(p.msgs[i].node, 2 + i);
                            if (i < p.msgs.length - 1) {
                                addEdge(p.msgs[i].node.id, p.msgs[i + 1].node.id, 1.5);
                            }
                        }
                    }
                });
            });
        }

        document.getElementById('stats').innerText = `Nodes: ${finalNodes.length} | Edges: ${finalEdges.length} | Files: ${fileSlugs.length}`;

        const spacingMultiplier = parseFloat(document.getElementById('node_dist').value);
        const layoutDirection = currentMode === 'path' ? 'LR' : 'UD';
        const levelSeparationVal = currentMode === 'path'
            ? Math.round(330 * spacingMultiplier)
            : Math.round(210 * spacingMultiplier);
        const nodeSpacingVal = currentMode === 'path'
            ? Math.round(150 * spacingMultiplier)
            : Math.round(260 * spacingMultiplier);
        const treeSpacingVal = Math.round(320 * spacingMultiplier);

        const data = {
            nodes: new vis.DataSet(finalNodes),
            edges: new vis.DataSet(finalEdges)
        };

        const options = {
            interaction: {
                hover: true,
                hoverConnectedEdges: true,
                selectConnectedEdges: true,
                tooltipDelay: 150
            },
            groups: {
                root: { shape: 'star', borderWidth: 2, color: { background: '#FFD700', border: '#FFF' }, font: { color: '#FFF', size: 18, bold: true } },
                category: { shape: 'ellipse', borderWidth: 2, color: { background: '#8A2BE2', border: '#A855F7' }, font: { color: '#FFF', size: 14, bold: true } },
                cluster: { shape: 'diamond', borderWidth: 2, color: { background: '#F59E0B', border: '#FBBF24' }, font: { color: '#FFF', size: 12 } },
                user: { 
                    shape: 'box',
                    widthConstraint: { minimum: 170, maximum: 230 },
                    margin: { top: 10, bottom: 10, left: 14, right: 14 }, 
                    borderWidth: 2,
                    color: {
                        background: '#1E3A8A',
                        border: '#3B82F6',
                        highlight: { background: '#1D4ED8', border: '#93C5FD' },
                        hover: { background: '#1E40AF', border: '#60A5FA' }
                    }, 
                    font: { color: '#FFF', size: 11, multi: 'html', align: 'left' } 
                },
                bot: { 
                    shape: 'box',
                    widthConstraint: { minimum: 170, maximum: 230 },
                    margin: { top: 10, bottom: 10, left: 14, right: 14 }, 
                    borderWidth: 2,
                    color: {
                        background: '#064E3B',
                        border: '#10B981',
                        highlight: { background: '#047857', border: '#6EE7B7' },
                        hover: { background: '#065F46', border: '#34D399' }
                    }, 
                    font: { color: '#FFF', size: 11, multi: 'html', align: 'left' } 
                }
            },
            edges: {
                color: { color: '#60A5FA', highlight: '#93C5FD', hover: '#93C5FD', opacity: 0.85 },
                width: 1.5,
                selectionWidth: 2.5,
                hoverWidth: 0.8,
                arrows: {
                    to: { enabled: true, scaleFactor: 0.75, type: 'arrow' }
                },
                smooth: {
                    enabled: true,
                    type: 'cubicBezier',
                    forceDirection: layoutDirection === 'LR' ? 'horizontal' : 'vertical',
                    roundness: 0.4
                },
                arrowStrikethrough: false 
            },
            layout: {
                hierarchical: {
                    enabled: true,
                    direction: layoutDirection,
                    sortMethod: 'directed',
                    shakeTowards: 'roots',
                    blockShifting: true,
                    edgeMinimization: true,
                    parentCentralization: true,
                    nodeSpacing: nodeSpacingVal,
                    treeSpacing: treeSpacingVal,
                    levelSeparation: levelSeparationVal
                }
            },
            physics: { enabled: false } 
        };

        if (network) network.destroy();
        network = new vis.Network(container, data, options);

        network.on("afterDrawing", function (ctx) {
            const nodePositions = network.getPositions();
            const nodes = data.nodes.get(); 
            
            nodes.forEach(node => {
                if (node.customTopLabel) {
                    const pos = nodePositions[node.id];
                    if (!pos) return;
                    
                    const textX = pos.x;
                    const offset = (node.size || 20) + 12;
                    
                    ctx.font = "bold 15px Arial, sans-serif";
                    ctx.textAlign = "center";
                    ctx.textBaseline = "bottom";
                    const topY = pos.y - offset; 
                    
                    ctx.lineWidth = 4;
                    ctx.strokeStyle = "#0a0a0a";
                    ctx.strokeText(node.customTopLabel, textX, topY);
                    ctx.fillStyle = "#FFFFFF";
                    ctx.fillText(node.customTopLabel, textX, topY);
                }
            });
        });
    }

    document.getElementById('cluster_count').addEventListener('input', (e) => {
        document.getElementById('val_cluster').innerText = e.target.value;
    });
    document.getElementById('iter_count').addEventListener('input', (e) => {
        document.getElementById('val_iter').innerText = e.target.value;
    });
    document.getElementById('node_dist').addEventListener('input', (e) => {
        document.getElementById('val_dist').innerText = e.target.value;
        if(rawGraphData.nodes.length > 0) updateVisualization(); 
    });
    
    document.getElementById('n_turn').addEventListener('input', (e) => {
        const val = e.target.value;
        document.getElementById('val_nturn').innerText = val === "0" ? "Unlimited" : val;
    });

    function toggleLoading(show, mainText="", subText="") { 
        document.getElementById('loading-overlay').style.display = show ? 'flex' : 'none'; 
        if(mainText) document.getElementById('loading-text').innerText = mainText;
        if(subText) document.getElementById('loading-subtext').innerText = subText;
    }
</script>
</body>
</html>