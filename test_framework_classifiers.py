import sys
import os
import json
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from transformers import pipeline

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

from backend.classifier_setfit import setfit_classify



def build_framework_configs():
    """將各領域的分散設定，包裝成標準化 Dictionary"""
    # 💡 修正 2：已刪除舊的 cands 生成邏輯，直接使用匯入的常數
    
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
        #"ICAP_roleplay": {
        #    "dataset_path": "test/test_roleplay_srl_icap.json",
        #    "default_label": "Unidentified",
        #    "candidates": ICAP_CANDIDATES,
        #    "mapping": ICAP_MAPPING,
        #    "keywords": HC_ICAP_KEYWORDS,
        #    "dummy": ICAP_DUMMY,
        #    "zs_template": ICAP_ZS_TEMPLATE,
        #    "zs_threshold": ICAP_THRESHOLD,
        #    "llm_prompt": ICAP_LLM_PROMPT,
        #    "ground_truth_key": "icap"
        #},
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

def run_evaluation():
    classifier_pipeline = get_zero_shot_pipeline()    
    frameworks = build_framework_configs()
    print("\n🚀 啟動綜合效能測試 (包含 Hybrid 分類器)...")
    
    for fw_name, config in frameworks.items():
        dataset_path = config["dataset_path"]
        
        if not os.path.exists(dataset_path):
            print(f"\n⚠️ 找不到資料集 {dataset_path}，略過 {fw_name} 測試。")
            continue
            
        with open(dataset_path, 'r', encoding='utf-8') as f:
            test_data = json.load(f)

        print(f"\n==================================================")
        print(f" 🎯 正在測試 Framework: {fw_name}")
        print(f" 📁 測試資料: {dataset_path} (總資料數: {len(test_data)})")
        print(f"==================================================")
        
        y_true, y_pred_rule, y_pred_zs, y_pred_hybrid, y_pred_llm, y_pred_setfit = [], [], [], [], [], []
        gt_key = config["ground_truth_key"]
        default_label = config["default_label"]
        
        valid_samples = 0
        missing_keys = 0
        
        for item in test_data:
            text = item.get('text', '')
            
            if gt_key not in item:
                missing_keys += 1
                continue
                
            truth = item.get(gt_key)
            truth_str = str(truth[0]) if isinstance(truth, list) and len(truth) > 0 else str(truth)
            y_true.append(truth_str)
            
            # 各分類器推論
            #y_pred_rule.append(str(rule_based_classify(text, config)))
            #y_pred_zs.append(str(zero_shot_classify(text, classifier_pipeline, config)))
            #y_pred_hybrid.append(str(hybrid_classify(text, classifier_pipeline, config)))
            #y_pred_llm.append(str(llm_classify(text, config)))
            y_pred_setfit.append(str(setfit_classify(text, config)))          
            
            valid_samples += 1
            
        if valid_samples == 0:
            print(f" ❌ 警告：在 {dataset_path} 中找不到欄位為 '{gt_key}' 的標籤！")
            continue
            
        print(f" 📊 實際有效測試樣本數: {valid_samples} (略過 {missing_keys} 筆無標籤資料)\n")
        current_threshold = config.get("zs_threshold", 0.0)    
        classifiers = [
            #("Rule-Based", y_pred_rule),
            #(f"Zero-Shot (TS={current_threshold})", y_pred_zs),
            #("Hybrid (Rule+ZS)", y_pred_hybrid),
            #("LLM", y_pred_llm),
            ("setfit_classify", y_pred_setfit)
        ]
        
        for clf_name, y_pred in classifiers:
            covered_count = sum(1 for p in y_pred if p != default_label)
            total_count = len(y_pred)
            coverage_rate = (covered_count / total_count) * 100 if total_count > 0 else 0.0
            
            acc = accuracy_score(y_true, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted', zero_division=0)
            
            print(f"➤ {clf_name} Classifier:")
            print(f"   Coverage : {covered_count}/{total_count} ({coverage_rate:.1f}%)")
            print(f"   Accuracy : {acc*100:.1f}%")
            print(f"   Precision: {precision*100:.1f}% | Recall: {recall*100:.1f}% | F1: {f1:.3f}\n")
            
if __name__ == "__main__":
    run_evaluation()
