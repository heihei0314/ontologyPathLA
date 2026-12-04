# Watson/test/test_performance_metrics.py
import os
import sys
import re
import json
import glob
import datetime
import warnings
from collections import Counter

os.environ["TOKENIZERS_PARALLELISM"] = "false"
try:
    import transformers
    transformers.logging.set_verbosity_error()
except ImportError:
    pass

warnings.filterwarnings("ignore")

current_dir = os.path.dirname(os.path.abspath(__file__))
root_dir = os.path.dirname(current_dir)
if root_dir not in sys.path:
    sys.path.append(root_dir)
if current_dir not in sys.path:
    sys.path.append(current_dir)

try:
    from backend.ontology_pdev import classify_concept_and_levels, analyze_course_concept
    from backend.ontology_path import classify_srl_icap, extract_session_paths, analyze_path_flow
except ImportError:
    from ontology_pdev import classify_concept_and_levels, analyze_course_concept
    from ontology_path import classify_srl_icap, extract_session_paths, analyze_path_flow

try:
    from test_framework_classifiers import run_evaluation
except ImportError:
    print("⚠️ 無法載入 test_framework_classifiers.py，請確認檔案是否存在。")
    def run_evaluation():
        print("❌ 找不到測試框架模組，略過執行。")


class Logger:
    def __init__(self, filename):
        self.terminal = sys.stdout
        self.log = open(filename, "w", encoding="utf-8")
        
        current_time_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.log.write("# 📊 Watson 系統效能與量化測試報告\n\n")
        self.log.write(f"**測試時間 (Test Time):** {current_time_str}\n\n```text\n")

    def write(self, message):
        self.terminal.write(message)
        self.log.write(message)

    def flush(self):
        self.terminal.flush()
        self.log.flush()

    def close(self):
        self.log.write("\n```\n")
        self.log.close()


def load_json_file_as_sessions(filepath):
    sessions = []
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
                if isinstance(data, dict):
                    for key, value in data.items():
                        if isinstance(value, list):
                            sessions.append({"id": key, "history": value})
                        elif isinstance(value, dict) and "history" in value:
                            sessions.append({"id": key, "history": value["history"]})
                elif isinstance(data, list):
                    sessions.append({"id": os.path.basename(filepath), "history": data})
                
                for session_data in sessions:
                    for item in session_data["history"]:
                        if isinstance(item, dict) and "text" in item and "user" not in item:
                            item["user"] = item["text"]
        except Exception as e:
            print(f"⚠️ 讀取檔案失敗 {filepath}: {e}")
    return sessions

def load_test_history(history_dir):
    all_sessions = []
    if os.path.exists(history_dir) and os.path.isdir(history_dir):
        for fpath in glob.glob(os.path.join(history_dir, "*.json")):
            all_sessions.extend(load_json_file_as_sessions(fpath))
    else:
        print(f"⚠️ 找不到資料夾或該路徑不是目錄: {history_dir}")
    return all_sessions

def format_distribution(counter_obj):
    total = sum(counter_obj.values())
    if total == 0: return "{}"
    formatted_items = []
    for key, count in counter_obj.most_common():
        pct = (count / total) * 100
        formatted_items.append(f"'{key}': {count} ({pct:.1f}%)")
    return "{ " + ", ".join(formatted_items) + " }"


def test_direct_ontology_sanity_check():
    print("="*60)
    print("🧪 測試: Ontology 模組健康度快速抽測 (Direct Sanity Check)")
    print("="*60)
    
    test_sentences = [
        "I plan to set my goal and outline the strategies for the upcoming exam.",
        "I am designing a new rubrics model to evaluate student performance.",
        "Could you explain the difference between active learning and constructive feedback?",
        "Hello! Just saying hi."
    ]

    print("\n--- a. 測試 backend/ontology_path.py (SRL & ICAP) ---")
    for text in test_sentences:
        srl, icap = classify_srl_icap(text)
        print(f"• Input : '{text}'")
        print(f"  Result: SRL -> [{srl}] | ICAP -> [{icap}]")

    print("\n--- b. 測試 backend/ontology_pdev.py (Concept & Taxonomy) ---")
    for text in test_sentences:
        concepts, level_key, level_label, weight = classify_concept_and_levels(text)
        print(f"• Input : '{text}'")
        print(f"  Result: Concept -> {concepts} | Taxonomy -> [{level_key}] (Weight: {weight})")
    print("\n✅ 模組健康度抽測完成，繼續執行大樣本效能評估...\n")


def test_framework_classifiers_evaluation():
    print("="*60)
    print("🧪 測試: 綜合效能與模型框架測試 (Framework Classifiers)")
    print("="*60)
    
    original_cwd = os.getcwd()
    try:
        os.chdir(root_dir)
        run_evaluation()
    except Exception as e:
        print(f"❌ 執行框架測試時發生錯誤: {e}")
    finally:
        os.chdir(original_cwd)
    print()


def test_path_metrics(sessions, title):
    print("="*60)
    print(f"🔄 測試: 認知狀態分佈 (Cognitive Categories)  - {title}")
    print("="*60)
    
    user_msgs = []
    for session_data in sessions:
        history = session_data.get("history", [])
        msgs_in_session = [
            m.get("user", m.get("content", "")) 
            for m in history 
            if isinstance(m, dict) and ("user" in m or m.get("role") == "user")
        ]
        user_msgs.extend(msgs_in_session)
    
    srl_counter, icap_counter = Counter(), Counter()
    print(f"⏳ 正在分析 {len(user_msgs)} 筆對話的狀態...")
    for text in user_msgs:
        srl, icap = classify_srl_icap(str(text))
        srl_counter[srl] += 1
        icap_counter[icap] += 1
    
    print(f"• 測試樣本數 (Steps Processed) : {len(user_msgs)} steps")
    print(f"• SRL Phases 狀態分佈          : {format_distribution(srl_counter)}")
    print(f"• ICAP Categories 狀態分佈     : {format_distribution(icap_counter)}\n")

def test_cognitive_path_analysis(sessions, title):
    print("="*60)
    print(f"🔄 測試： 認知路徑與教育診斷分析 (Cognitive Path & Diagnostic) - {title}")
    print("="*60)
    
    if not sessions:
        print("⚠️ 無有效資料可供分析。")
        return
        
    icap_paths = Counter()
    srl_paths = Counter()
    
    path_lengths = []
    icap_metrics = Counter()
    srl_metrics = Counter()
    
    total_msgs = 0
    valid_path_count = 0
    path_idx = 1
    
    for session_data in sessions:
        session_id = session_data.get("id", f"Session_{path_idx}")
        history = session_data.get("history", [])
        
        path_json, msg_count = extract_session_paths(session_id, history)
        total_msgs += msg_count
        
        if path_json:
            icap_str = path_json["icap_path_string"]
            srl_str = path_json["srl_path_string"]
            steps_count = len(path_json["steps"])
            
            path_lengths.append(steps_count)
            
            # 💡 Helper to generate BOTH the JSON-formatted string and the simplified string
            def format_paths(path_string):
                if not path_string: return "", ""
                parts = path_string.split(" -> ")
                if not parts: return "", ""
                
                json_elements = []
                simplified_elements = []
                
                current = parts[0]
                count = 1
                for p in parts[1:]:
                    if p == current:
                        count += 1
                    else:
                        json_elements.append(f'{{"{current}": {count}}}')
                        simplified_elements.append(current)
                        current = p
                        count = 1
                
                # Append the final element
                json_elements.append(f'{{"{current}": {count}}}')
                simplified_elements.append(current)
                
                return " -> ".join(json_elements), " -> ".join(simplified_elements)
            
            # Extract formatted strings
            #compressed_icap_str, simplified_icap_str = format_paths(icap_str)
            compressed_srl_str, simplified_srl_str = format_paths(srl_str)

            #if simplified_icap_str:
                # Group by simplified path (counts removed)
                #icap_paths[simplified_icap_str] += 1
                
                #if "Passive -> Active -> Constructive -> Interactive" in icap_str:
                    #icap_metrics["🌟 鷹架爬升 (Scaffolding Up)"] += 1
                #if "Constructive -> Interactive" in icap_str or "Interactive -> Constructive" in icap_str:
                    #icap_metrics["🌟 高階震盪 (High-Level Oscillation)"] += 1
                #if "Constructive -> Passive" in icap_str or "Interactive -> Passive" in icap_str:
                    #icap_metrics["⚠️ 斷崖式放棄 (Cliff-Drop Regression)"] += 1
                
                #icap_set = set(icap_str.split(" -> "))
                #if icap_set.issubset({"Passive", "Active"}) and steps_count >= 3:
                    #icap_metrics["⚠️ 低階停滯 (Low-Level Stagnation)"] += 1

            if simplified_srl_str:
                # Group by simplified path (counts removed) for clean output
                srl_paths[simplified_srl_str] += 1
                
                # 1. Self-Regulation Mastery
                if "Forethought -> Performance -> Reflection" in simplified_srl_str:
                    srl_metrics["🌟 Self-Regulation Mastery (自我調節精通)"] += 1
                
                # 2. Adapting to Autonomy
                elif "Performance -> Forethought" in simplified_srl_str and "Reflection" not in simplified_srl_str:
                    srl_metrics["🔄 Adapting to Autonomy (適應自主)"] += 1
                
                # 3. Initial Struggle
                # 💡 Updated Regex to match the new JSON format: {"Performance": 2}
                elif re.search(r'\{"Performance": ([2-9]|\d{2,})\}', compressed_srl_str) or \
                     re.search(r'\{"Forethought": ([2-9]|\d{2,})\}', compressed_srl_str):
                    srl_metrics["⚠️ Initial Struggle (初期掙扎)"] += 1
                    
            valid_path_count += 1
            path_idx += 1
            
    avg_length = sum(path_lengths) / len(path_lengths) if path_lengths else 0
    max_length = max(path_lengths) if path_lengths else 0
    
    print(f"⏳ 正在分析全樣本共 {total_msgs} 筆對話的狀態轉換...")
    print(f"• 有效轉換次數 : {valid_path_count} 次")
    print(f"• 路徑長度統計 : 平均 {avg_length:.1f} 步 / 最長 {max_length} 步\n")
    
    def print_diagnostics(metrics_counter, name, total_paths):
        print(f"【 {name} 理論行為模式診斷 】")
        if not metrics_counter:
            print("   - 未偵測到特定的理論行為模式。")
        else:
            for pattern, count in metrics_counter.most_common():
                percentage = (count / total_paths) * 100 if total_paths > 0 else 0
                print(f"   - {pattern:<45} : {count:3d} 筆路徑符合 ({percentage:5.1f}%)")
        print()

    #print_diagnostics(icap_metrics, "ICAP")
    print_diagnostics(srl_metrics, "SRL", valid_path_count)
    
    def print_top_paths(path_counter, name):
        print(f"【 {name} 完整路徑分佈 (Top Paths) 】")
        total_paths = sum(path_counter.values())
        if total_paths > 0:
            for path, count in path_counter.most_common(15):
                percentage = (count / total_paths) * 100
                print(f"   - {path:<60} : {count:3d} 次 ({percentage:5.1f}%)")
        else:
            print("   - 無長度達標的連續路徑紀錄")
        print()

    # Prints the cleanly grouped paths without counts (e.g., Forethought -> Performance)
    #print_top_paths(icap_paths, "ICAP")
    print_top_paths(srl_paths, "SRL")


def test_node_data_structure():
    print("="*60)
    print("🔍 測試: Node 資訊儲存格式測試 (Data Structure Test)")
    print("="*60)
    
    watson_files = glob.glob(os.path.join(current_dir, "watson_history", "*.json"))
    roleplay_files = glob.glob(os.path.join(current_dir, "roleplay_history", "*.json"))
    
    dummy_config = {"N_TURN_SIZE": 4}

    def process_test_file(filepath, label):
        if not filepath:
            print(f"⚠️ 找不到 {label} 歷史紀錄檔案。")
            return
        
        print(f"\n--- 📁 測試 {label} 檔案: {os.path.basename(filepath)} ---")
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                raw_data = json.load(f)
            
            print("1. 檢驗 Path Flow 模式 Node 資料結構:")
            path_result = analyze_path_flow(raw_data, dummy_config)
            user_node_path = next((n for n in path_result["graph"]["nodes"] if n["group"] == "user"), None)
            if user_node_path:
                print("  ✅ 成功提取 Path 模式之 Student Node JSON:")
                print("  ", json.dumps(user_node_path, ensure_ascii=False))
            else:
                print("  ❌ Path 模式未能提取到 User Node")

            print("\n2. 檢驗 PDEV6800 模式 Node 資料結構:")
            pdev_result = analyze_course_concept(raw_data, dummy_config)
            user_node_pdev = next((n for n in pdev_result["graph"]["nodes"] if n["group"] == "user"), None)
            if user_node_pdev:
                print("  ✅ 成功提取 PDEV 模式之 Student Node JSON:")
                print("  ", json.dumps(user_node_pdev, ensure_ascii=False))
            else:
                print("  ❌ PDEV 模式未能提取到 User Node")

        except Exception as e:
            print(f"  ❌ 讀取或分析發生錯誤: {e}")

    process_test_file(watson_files[0] if watson_files else None, "Watson History 第一個檔案")
    process_test_file(roleplay_files[0] if roleplay_files else None, "RolePlay History 第一個檔案")
    print()


if __name__ == "__main__":
    current_time = datetime.datetime.now().strftime("%Y%m%d_%H%M")
    report_filename = f"performance_report_{current_time}.md"
    report_path = os.path.join(current_dir, report_filename)
    
    sys.stdout = Logger(report_path)

    try:
        test_direct_ontology_sanity_check()
        test_framework_classifiers_evaluation()
        
        
        watson_dir = os.path.join(current_dir, "watson_history")
        watson_sessions = load_test_history(watson_dir)
        
        roleplay_dir = os.path.join(current_dir, "roleplay_history")
        roleplay_sessions = load_test_history(roleplay_dir)
        
        has_data = any([watson_sessions, roleplay_sessions])
        
        if has_data:
            #test_node_data_structure()
            if watson_sessions:
                test_path_metrics(watson_sessions, "Watson")
                test_cognitive_path_analysis(watson_sessions, "Watson")   
            
            #if roleplay_sessions:
                #test_path_metrics(roleplay_sessions, "Challenger Roleplay")
                #test_cognitive_path_analysis(roleplay_sessions, "Challenger Roleplay")
            
            print(f"✅ 測試完成！報告已自動儲存至：{report_path}")
        else:
            print(f"❌ 請確認 {current_dir} 目錄下有正確的歷史紀錄資料夾 (如 watson_history, roleplay_history 等)。")
    finally:
        sys.stdout.close()
        sys.stdout = sys.stdout.terminal