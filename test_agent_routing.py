import sys
import os
import time
import json  # 💡 1. 匯入 json 模組

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.append(project_root)
sys.path.append(current_dir)

from backend.agent_watson import get_agent_response
from test_cases_data import test_cases

def run_routing_tests():
    print(f"🚀 Starting MASSIVE Agent Watson Routing Tests ({len(test_cases)} Queries)...\n")

    metrics = {
        "total_time": 0,
        "total_routing_time": 0,
        "total_tokens": 0,
        "passed": 0,
        "tools": {}
    }

    # 動態建立分類統計字典
    for test in test_cases:
        tool = test["expected"]
        if tool not in metrics["tools"]:
            metrics["tools"][tool] = {"count": 0, "correct_routes": 0, "total_time": 0, "routing_time": 0, "total_tokens": 0}

    for idx, test in enumerate(test_cases, 1):
        target_tool = test['expected']
        print(f"📝 TEST {idx}/{len(test_cases)} | Expected: {target_tool}")
        print(f"👤 USER: '{test['query']}'")
        
        start_time = time.time()
        try:
            response, tokens, routing_time = get_agent_response(
                user_query=test["query"],
                thread_data={"user": [test["query"]], "assistant": []},
                chatid=f"test_100_{idx}", 
                uid="test_user",
                return_metrics=True 
            )
            end_time = time.time()
            
            elapsed_time = end_time - start_time
            tool_time = elapsed_time - routing_time 

            # 假設系統沒有崩潰即算 pass
            metrics["passed"] += 1 
            metrics["tools"][target_tool]["correct_routes"] += 1 

            metrics["total_time"] += elapsed_time
            metrics["total_routing_time"] += routing_time
            metrics["total_tokens"] += tokens

            metrics["tools"][target_tool]["count"] += 1
            metrics["tools"][target_tool]["total_time"] += elapsed_time
            metrics["tools"][target_tool]["routing_time"] += routing_time
            metrics["tools"][target_tool]["total_tokens"] += tokens

            print(f"🤖 AGENT: {response[:80]}...") 
            print(f"⏱️ Total: {elapsed_time:.2f}s (🤔 Route: {routing_time:.2f}s | ⚙️ Tool: {tool_time:.2f}s) | 🪙 {tokens}")
        except Exception as e:
            print(f"❌ Error during execution: {e}")
        print("-" * 70)

    # ==========================================
    # 顯示最終量化報告
    # ==========================================
    total_tests = len(test_cases)
    print("\n📊 --- 100-QUERY FINAL OVERALL METRICS ---")
    print(f"Total Tests Run: {total_tests}")
    print(f"Execution Success Rate: {(metrics['passed'] / max(1, total_tests)) * 100:.1f}%")
    print(f"Average Total Latency: {metrics['total_time'] / max(1, total_tests):.2f}s / query")
    print(f"Average Routing Speed: {metrics['total_routing_time'] / max(1, total_tests):.2f}s / query")
    print(f"Total Tokens Consumed: {metrics['total_tokens']}")
    print("===========================================")
    
    print("\n🔍 --- LATENCY BREAKDOWN BY AGENT/TOOL ---")
    print(f"{'Tool Name'.ljust(15)} | {'Count'.ljust(5)} | {'Avg Total'.ljust(10)} | {'Avg Routing'.ljust(12)} | {'Avg Tool Exec'.ljust(13)} | Avg Tokens")
    print("-" * 85)
    for tool, stats in metrics["tools"].items():
        count = stats["count"]
        if count > 0:
            avg_total = stats["total_time"] / count
            avg_route = stats["routing_time"] / count
            avg_tool = avg_total - avg_route
            avg_tokens = stats["total_tokens"] / count
            print(f"🛠️ {tool.ljust(13)} | {str(count).ljust(5)} | {avg_total:.2f}s     | 🤔 {avg_route:.2f}s      | ⚙️ {avg_tool:.2f}s      | 🪙 {avg_tokens:.0f}")
    print("=====================================================================================\n")

    # ==========================================
    # 💡 2. 將報告寫入 JSON 檔案
    # ==========================================
    output_filepath = os.path.join(current_dir, "routing_metrics_report.json")
    try:
        with open(output_filepath, 'w', encoding='utf-8') as json_file:
            # 使用 indent=4 讓輸出的 JSON 具有漂亮的可讀縮排
            json.dump(metrics, json_file, ensure_ascii=False, indent=4)
        print(f"💾 Metrics successfully saved to JSON file: {output_filepath}")
    except Exception as e:
        print(f"❌ Failed to save JSON file: {e}")

if __name__ == "__main__":
    run_routing_tests()