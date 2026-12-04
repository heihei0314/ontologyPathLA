# Watson/backend/ontology_path.py
import os
import sys
from transformers import pipeline

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

try:
    from backend.classifier_hybrid import hybrid_classify
    from backend.config_srl import (
        SRL_CANDIDATES, SRL_MAPPING, HC_SRL_KEYWORDS,
        SRL_DUMMY, SRL_ZS_TEMPLATE, SRL_THRESHOLD, SRL_LLM_PROMPT
    )
    from backend.config_icap import (
        ICAP_CANDIDATES, ICAP_MAPPING, HC_ICAP_KEYWORDS,
        ICAP_DUMMY, ICAP_ZS_TEMPLATE, ICAP_THRESHOLD, ICAP_LLM_PROMPT
    )
except ImportError:
    from classifier_hybrid import hybrid_classify
    from config_srl import (
        SRL_CANDIDATES, SRL_MAPPING, HC_SRL_KEYWORDS,
        SRL_DUMMY, SRL_ZS_TEMPLATE, SRL_THRESHOLD, SRL_LLM_PROMPT
    )
    from config_icap import (
        ICAP_CANDIDATES, ICAP_MAPPING, HC_ICAP_KEYWORDS,
        ICAP_DUMMY, ICAP_ZS_TEMPLATE, ICAP_THRESHOLD, ICAP_LLM_PROMPT
    )

print("⏳ Loading Zero-Shot Classifier for Path Analysis Flow...")
try:
    classifier = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    print("✅ Zero-Shot Classifier loaded successfully!")
except Exception as e:
    print(f"❌ Failed to load classifier: {e}")
    classifier = None

SRL_CONFIG = {
    "default_label": "Unidentified",
    "candidates": SRL_CANDIDATES,
    "mapping": SRL_MAPPING,
    "keywords": HC_SRL_KEYWORDS,
    "dummy": SRL_DUMMY,
    "zs_template": SRL_ZS_TEMPLATE,
    "zs_threshold": SRL_THRESHOLD
}

ICAP_CONFIG = {
    "default_label": "Unidentified",
    "candidates": ICAP_CANDIDATES,
    "mapping": ICAP_MAPPING,
    "keywords": HC_ICAP_KEYWORDS,
    "dummy": ICAP_DUMMY,
    "zs_template": ICAP_ZS_TEMPLATE,
    "zs_threshold": ICAP_THRESHOLD
}

def classify_srl_icap(text):
    """💡 使用 Hybrid 分類器進行 SRL 與 ICAP 推論"""
    srl_phase = hybrid_classify(text, classifier, SRL_CONFIG)
    icap_mode = hybrid_classify(text, classifier, ICAP_CONFIG)
    return srl_phase, icap_mode


# ==========================================================
# 💡 由後端負責提取完整 Session 路徑的專屬函數 (支援詳細對話軌跡)
# ==========================================================
def extract_session_paths(session_id, messages):
    """
    擷取單一 Session 的完整學習軌跡 (SRL 與 ICAP)。
    徹底剔除 Unidentified 狀態，回傳包含結構化資料的字典與處理的對話數。
    """
    user_msgs = [
        m.get("user", m.get("content", "")) 
        for m in messages 
        if isinstance(m, dict) and ("user" in m or m.get("role") == "user")
    ]
    
    if not user_msgs:
        return None, 0

    session_icaps = []
    session_srls = []
    steps = []

    for text in user_msgs:
        srl, icap = classify_srl_icap(str(text))
        
        # 💡 關鍵修復：分別剔除 SRL 與 ICAP 的 Unidentified 標籤
        if icap != "Unidentified":
            session_icaps.append(icap)
            
        if srl != "Unidentified":
            session_srls.append(srl)
            
        # 只要其中有一個屬於有效標籤，就記錄詳細 Step 節點
        if icap != "Unidentified" or srl != "Unidentified":
            steps.append({
                "srl": srl,
                "icap": icap,
                "text": str(text).strip()
            })

    # 💡 只有當個別狀態轉移數 >= 2 時，才組裝成有效軌跡字串，否則清空
    icap_path_str = " -> ".join(session_icaps) if len(session_icaps) >= 2 else ""
    srl_path_str = " -> ".join(session_srls) if len(session_srls) >= 2 else ""

    path_data = None
    # 只要 ICAP 或 SRL 任何一方有形成有效軌跡，即視為有效 Session
    if icap_path_str or srl_path_str:
        path_data = {
            "session_id": session_id,
            "srl_path_string": srl_path_str,
            "icap_path_string": icap_path_str,
            "steps": steps
        }

    return path_data, len(user_msgs)


def analyze_path_flow(messages, config):
    """💡 核心圖譜路徑分析 (Path Analysis Flow)"""
    try:
        path_window_size = int(config.get('N_TURN_SIZE', 4))
    except (ValueError, TypeError):
        path_window_size = 4
        
    nodes, edges, node_ids = [], [], set()
    MAX_USER_MSG = 50
    user_msg_count = 0
    cut_index = 0
    
    for i in range(len(messages) - 1, -1, -1):
        msg = messages[i]
        role = "user" if "user" in msg else ("bot" if ("bot" in msg or "assistant" in msg) else msg.get("role", "unknown"))
        if role == "user": user_msg_count += 1
        if user_msg_count > MAX_USER_MSG:
            cut_index = i + 1
            break
            
    if cut_index > 0: messages = messages[cut_index:]

    def add_node(n_id, label, group, level, title="", size=20, shape="box"):
        if n_id not in node_ids:
            nodes.append({"id": n_id, "label": label, "group": group, "level": level, "title": title or label, "size": size, "shape": shape})
            node_ids.add(n_id)

    def add_edge(from_id, to_id, width=1):
        edges.append({"from": from_id, "to": to_id, "label": "", "width": width})

    path_steps, curr_step = [], []
    user_count_in_step = 0
    
    for msg in messages:
        role = "user" if "user" in msg else ("bot" if ("bot" in msg or "assistant" in msg) else msg.get("role", "unknown"))
        content = msg.get("user", msg.get("bot", msg.get("assistant", msg.get("content", ""))))
        if isinstance(content, list): content = " ".join([str(c) for c in content])
        content = str(content).strip()
        if not content: continue

        if path_window_size > 0 and role == "user" and user_count_in_step >= path_window_size:
            path_steps.append(curr_step)
            curr_step = []
            user_count_in_step = 0

        curr_step.append({"role": role, "content": content})
        if role == "user": user_count_in_step += 1
            
    if curr_step: path_steps.append(curr_step)

    prev_step_id = None
    for s_idx, step in enumerate(path_steps):
        user_texts = [m["content"] for m in step if m["role"] == "user"]
        step_node_id = f"path_step_{s_idx}"
        step_level = s_idx * 2

        if user_texts:
            srl_phase, icap_mode = classify_srl_icap(user_texts[0])
            t_label = f"Step {s_idx+1}\nSRL: {srl_phase}\nICAP: {icap_mode}"
            t_title = f"Path Step {s_idx+1}\n• SRL Phase: {srl_phase}\n• ICAP Mode: {icap_mode}"
        else:
            t_label = f"Step {s_idx+1}"
            t_title = f"Path Step {s_idx+1}"

        add_node(step_node_id, t_label, "cluster", level=step_level, title=t_title, size=24, shape="diamond")
        if prev_step_id: add_edge(prev_step_id, step_node_id, width=3)
        prev_step_id = step_node_id

        msg_level = step_level + 1
        prev_bot_text = ""
        
        for m_idx, msg in enumerate(step):
            m_node_id = f"msg_{s_idx}_{m_idx}"
            content = msg["content"]
            role = msg["role"]
            disp = content[:15] + "..." if len(content) > 15 else content

            if role == "bot":
                prev_bot_text = content
                lbl = f"🤖\n{disp}"
                grp = "bot"
                add_node(m_node_id, lbl, grp, level=msg_level, title=content, size=14, shape="box")
            else:
                contextual_text = f"AI asked: '{prev_bot_text}'. Student answered: '{content}'" if prev_bot_text else content
                srl, icap = classify_srl_icap(contextual_text)
                lbl = f"👤 [{srl}]\n{disp}"
                grp = "user"
                add_node(m_node_id, lbl, grp, level=msg_level, title=content, size=14, shape="box")
                
            add_edge(step_node_id, m_node_id, width=1)

    return {"graph": {"nodes": nodes, "edges": edges}, "stats": {"nodes": len(nodes), "relations": len(edges)}}