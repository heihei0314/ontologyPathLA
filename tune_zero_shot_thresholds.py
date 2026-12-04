import sys
import os
import json
import warnings
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from transformers import pipeline

# 忽略無效計算的警告訊息
warnings.filterwarnings('ignore', category=RuntimeWarning)

# 確保 Python 能找到 backend 目錄
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from backend.classifier_rule_based import rule_based_classify
from backend.classifier_zero_shot import zero_shot_classify, get_zero_shot_pipeline
from backend.classifier_llm import llm_classify
from backend.classifier_hybrid import hybrid_classify

from backend.config_srl import SRL_CANDIDATES, SRL_MAPPING, HC_SRL_KEYWORDS, SRL_DUMMY, SRL_ZS_TEMPLATE, SRL_THRESHOLD, SRL_LLM_PROMPT
from backend.config_icap import ICAP_CANDIDATES, ICAP_MAPPING, HC_ICAP_KEYWORDS, ICAP_DUMMY, ICAP_ZS_TEMPLATE, ICAP_THRESHOLD, ICAP_LLM_PROMPT

# 💡 修正 1：匯入正確的新變數，移除舊變數
from backend.config_course import (
    CONCEPT_CANDIDATES, CONCEPT_MAPPING, HC_CONCEPT_KEYWORDS,
    TAXONOMY_CANDIDATES, TAXONOMY_MAPPING, HC_TAXONOMY_KEYWORDS,
    CONCEPT_DUMMY, CONCEPT_ZS_TEMPLATE, CONCEPT_THRESHOLD, CONCEPT_LLM_PROMPT, 
    TAXONOMY_DUMMY, TAXONOMY_ZS_TEMPLATE, TAXONOMY_THRESHOLD, TAXONOMY_LLM_PROMPT
)


def build_framework_configs():
    """載入 4 個 Framework 的 Zero-Shot 基礎設定"""
    return {
        #"SRL_roleplay": {
        #    "dataset_path": "test/test_roleplay_srl_icap.json",
        #    "default_label": "Unidentified",
        #    "candidates": SRL_CANDIDATES,
        #    "mapping": SRL_MAPPING,
        #    "keywords": HC_SRL_KEYWORDS,
        #    "dummy": SRL_DUMMY,
        #    "zs_template": SRL_ZS_TEMPLATE,
        #    "zs_threshold": SRL_THRESHOLD,
        #    "llm_prompt": SRL_LLM_PROMPT,
        #    "ground_truth_key": "srl"
        #},
        "ICAP_roleplay": {
            "dataset_path": "test/test_roleplay_srl_icap.json",
            "default_label": "Unidentified",
            "candidates": ICAP_CANDIDATES,
            "mapping": ICAP_MAPPING,
            "keywords": HC_ICAP_KEYWORDS,
            "dummy": ICAP_DUMMY,
            "zs_template": ICAP_ZS_TEMPLATE,
            "zs_threshold": ICAP_THRESHOLD,
            "llm_prompt": ICAP_LLM_PROMPT,
            "ground_truth_key": "icap"
        },
        "SRL_watson": {
            "dataset_path": "test/test_watson_srl_icap.json",
            "default_label": "Unidentified",
            "candidates": SRL_CANDIDATES,
            "mapping": SRL_MAPPING,
            "keywords": HC_SRL_KEYWORDS,
            "dummy": SRL_DUMMY,
            "zs_template": SRL_ZS_TEMPLATE,
            "zs_threshold": SRL_THRESHOLD,
            "llm_prompt": SRL_LLM_PROMPT,
            "ground_truth_key": "srl"
        },
        #"ICAP_watson": {
         #   "dataset_path": "test/test_watson_srl_icap.json",
         #   "default_label": "Unidentified",
         #   "candidates": ICAP_CANDIDATES,
         #   "mapping": ICAP_MAPPING,
         #   "keywords": HC_ICAP_KEYWORDS,
         #   "dummy": ICAP_DUMMY,
         #   "zs_template": ICAP_ZS_TEMPLATE,
         #   "zs_threshold": ICAP_THRESHOLD,
         #   "llm_prompt": ICAP_LLM_PROMPT,
         #   "ground_truth_key": "icap"
        #},
        "Concept": {
            "dataset_path": "test/test_watson_history.json",
            "default_label": "Others",
            "candidates": CONCEPT_CANDIDATES,  # 直接綁定
            "mapping": CONCEPT_MAPPING,        # 💡 修正 3：移除多餘的 {}
            "keywords": HC_CONCEPT_KEYWORDS,   # 💡 修正 3：移除多餘的 {}
            "dummy": CONCEPT_DUMMY,
            "zs_template": CONCEPT_ZS_TEMPLATE,
            "zs_threshold": CONCEPT_THRESHOLD,
            "llm_prompt": CONCEPT_LLM_PROMPT,
            "ground_truth_key": "ground_truth"
        }#,
        #"Taxonomy": {
        #    "dataset_path": "test/test_watson_history.json",
         #   "default_label": "Unidentified",
         #   "candidates": TAXONOMY_CANDIDATES, # 直接綁定
         #   "mapping": TAXONOMY_MAPPING,       # 💡 修正 3：移除多餘的 {}
         #   "keywords": HC_TAXONOMY_KEYWORDS,  # 💡 修正 3：移除多餘的 {}
         #   "dummy": TAXONOMY_DUMMY,
         #   "zs_template": TAXONOMY_ZS_TEMPLATE,
         #   "zs_threshold": TAXONOMY_THRESHOLD,
         #   "llm_prompt": TAXONOMY_LLM_PROMPT,
         #   "ground_truth_key": "cognitive_level"
        #}
    }

def tune_thresholds():
    
    classifier_pipeline = get_zero_shot_pipeline()
    
    frameworks = build_framework_configs()
    threshold_candidates = np.arange(0.10, 0.55, 0.05)

    print("\n🚀 開始 Zero-Shot Threshold 自動尋優...")

    for fw_name, config in frameworks.items():
        dataset_path = config["dataset_path"]
        if not os.path.exists(dataset_path):
            print(f"\n⚠️ 找不到資料集 {dataset_path}，略過 {fw_name}。")
            continue

        with open(dataset_path, 'r', encoding='utf-8') as f:
            test_data = json.load(f)

        gt_key = config["ground_truth_key"]
        default_label = config["default_label"]
        dummy = config["dummy"]
        mapping = config.get("mapping", {})

        y_true = []
        raw_results = []

        print(f"\n==================================================")
        print(f" 🎯 正在處理 Framework: {fw_name} (預先計算 NLI 分數...)")
        print(f"==================================================")

        # 💡 第一階段：提取數據並防呆
        for item in test_data:
            text = item.get('text', '')
            if gt_key not in item:
                continue

            truth = item.get(gt_key)
            truth_str = str(truth[0]) if isinstance(truth, list) and len(truth) > 0 else str(truth)
            y_true.append(truth_str)

            if len(text.strip()) < 10:
                raw_results.append(None)
            else:
                cands = config["candidates"] + [dummy]
                res = classifier_pipeline(text, candidate_labels=cands, hypothesis_template=config["zs_template"])
                raw_results.append(res)

        # 💡 安全檢查：避免沒有任何有效資料時進行評估導致崩潰
        if len(y_true) == 0:
            print(f"❌ 警告：在 {dataset_path} 中找不到欄位名稱為 '{gt_key}' 的有效標籤，略過尋優！")
            continue

        # 💡 第二階段：網格搜尋最佳 Threshold
        best_score = -1.0
        best_metrics = {"threshold": 0.0, "coverage": 0.0, "accuracy": 0.0, "f1": 0.0}

        print(f"{'Threshold':<10} | {'Coverage':<15} | {'Accuracy':<10} | {'F1-Score':<10}")
        print("-" * 55)

        for threshold in threshold_candidates:
            threshold = round(float(threshold), 2)
            y_pred = []

            for res in raw_results:
                if res is None:
                    y_pred.append(default_label)
                    continue

                top_label = res['labels'][0]
                top_score = res['scores'][0]

                if top_label == dummy or top_score < threshold:
                    y_pred.append(default_label)
                else:
                    pred = mapping.get(top_label, default_label) if mapping else top_label
                    y_pred.append(pred)

            covered_count = sum(1 for p in y_pred if p != default_label)
            total_count = len(y_pred)
            coverage_rate = (covered_count / total_count) * 100 if total_count > 0 else 0.0

            acc = accuracy_score(y_true, y_pred)
            _, _, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted', zero_division=0)

            composite_score = (coverage_rate / 100.0) * 0.4 + f1 * 0.6

            print(f"{threshold:<10.2f} | {covered_count}/{total_count} ({coverage_rate:>5.1f}%) | {acc*100:>8.1f}% | {f1*100:>8.1f}%")

            if composite_score > best_score:
                best_score = composite_score
                best_metrics = {
                    "threshold": threshold,
                    "coverage": coverage_rate,
                    "accuracy": acc * 100,
                    "f1": f1 * 100
                }

        print(f"\n 🏆 【{fw_name} 最佳門檻推薦】: THRESHOLD = {best_metrics['threshold']}")
        print(f"    最高綜合表現 -> Coverage: {best_metrics['coverage']:.1f}% | Accuracy: {best_metrics['accuracy']:.1f}% | F1: {best_metrics['f1']:.1f}%\n")

if __name__ == "__main__":
    tune_thresholds()