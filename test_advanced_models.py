import sys
import os
import json
import torch
import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer

# 如果有安裝 sentence-transformers (用於 E5)
try:
    from sentence_transformers import SentenceTransformer, util
    HAS_SBERT = True
except ImportError:
    HAS_SBERT = False

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# 匯入您的 Config 設定
from backend.config_srl import SRL_CANDIDATES, SRL_MAPPING, SRL_DUMMY
from backend.config_icap import ICAP_CANDIDATES, ICAP_MAPPING, ICAP_DUMMY, ICAP_ZS_TEMPLATE

# 假設您原有的 LLM 分類器
from backend.classifier_llm import llm_classify

def build_test_configs():
    """建立測試參數 (以 ICAP 為主要測試對象)"""
    return {
        "ICAP_roleplay": {
            "dataset_path": "test/test_roleplay_srl_icap.json", # 來自您的設定[cite: 7]
            "default_label": "Unidentified",
            "candidates": ICAP_CANDIDATES, # 來自您的設定[cite: 7]
            "mapping": ICAP_MAPPING,       # 來自您的設定[cite: 7]
            "dummy": ICAP_DUMMY,
            "zs_template": ICAP_ZS_TEMPLATE,
            "ground_truth_key": "icap"     # 來自您的設定[cite: 7]
        }
    }

# ==========================================
# 核心分類推論函數 (為不同模型量身打造)
# ==========================================

def run_nli_zero_shot(texts, pipeline_nli, config):
    """用於 DeBERTa-v3 與 RoBERTa 的 NLI 推論"""
    mapping = config["mapping"]
    template = config["zs_template"]
    dummy = config["dummy"]
    hypotheses = list(mapping.keys()) + [dummy]
    
    predictions = []
    for text in texts:
        result = pipeline_nli(text, hypotheses, hypothesis_template=template)
        top_label_desc = result['labels'][0]
        score = result['scores'][0]
        
        # 尋找對應的最終類別
        if top_label_desc == dummy or score < 0.20:
            predictions.append(config["default_label"])
        else:
            predictions.append(mapping.get(top_label_desc, config["default_label"]))
    return predictions

def run_bge_reranker(texts, tokenizer, model, config):
    """用於 BGE-Reranker (Cross-Encoder)"""
    mapping = config["mapping"]
    categories = list(mapping.values())
    descriptions = list(mapping.keys())
    
    predictions = []
    for text in texts:
        pairs = [[text, desc] for desc in descriptions]
        with torch.no_grad():
            inputs = tokenizer(pairs, padding=True, truncation=True, return_tensors='pt').to(model.device)
            scores = model(**inputs, return_dict=True).logits.view(-1,).float()
            
        best_idx = torch.argmax(scores).item()
        predictions.append(categories[best_idx])
    return predictions

def run_e5_bi_encoder(texts, model, config):
    """用於 Multilingual-E5 (Bi-Encoder 向量相似度)"""
    mapping = config["mapping"]
    categories = list(mapping.values())
    
    # E5 需要加上 passage 前綴
    descriptions = ["passage: " + desc for desc in mapping.keys()]
    desc_embeddings = model.encode(descriptions, convert_to_tensor=True)
    
    predictions = []
    for text in texts:
        # E5 需要加上 query 前綴
        query_embedding = model.encode(["query: " + text], convert_to_tensor=True)
        cos_scores = util.cos_sim(query_embedding, desc_embeddings)[0]
        best_idx = torch.argmax(cos_scores).item()
        predictions.append(categories[best_idx])
    return predictions

# ==========================================
# 評估主程式
# ==========================================
def evaluate_all_models():
    configs = build_test_configs()
    dataset_path = configs["ICAP_roleplay"]["dataset_path"]
    
    if not os.path.exists(dataset_path):
        print(f"❌ 找不到測試集檔案: {dataset_path}")
        return

    with open(dataset_path, 'r', encoding='utf-8') as f:
        test_data = json.load(f)

    # 提取有效測資
    gt_key = configs["ICAP_roleplay"]["ground_truth_key"]
    texts = []
    y_true = []
    for item in test_data:
        if gt_key in item:
            texts.append(item.get('text', ''))
            truth = item.get(gt_key)
            y_true.append(str(truth[0]) if isinstance(truth, list) else str(truth))

    print(f"✅ 成功載入 {len(texts)} 筆測試資料。準備開始多模型比較...\n")
    results = {}

    # ------------------------------------------------
    # 2. DeBERTa-v3 (NLI Zero-Shot)
    # ------------------------------------------------
    print("⏳ 2/5 正在測試 DeBERTa-v3 NLI...")
    pipe_deberta = pipeline("zero-shot-classification", model="MoritzLaurer/deberta-v3-large-zeroshot-v2.0", device=0 if torch.cuda.is_available() else -1)
    results["DeBERTa-v3 NLI"] = run_nli_zero_shot(texts, pipe_deberta, configs["ICAP_roleplay"])
    del pipe_deberta # 釋放記憶體

    # ------------------------------------------------
    # 3. RoBERTa (NLI Zero-Shot)
    # ------------------------------------------------
    print("⏳ 3/5 正在測試 RoBERTa-large NLI...")
    pipe_roberta = pipeline("zero-shot-classification", model="roberta-large-mnli", device=0 if torch.cuda.is_available() else -1)
    results["RoBERTa NLI"] = run_nli_zero_shot(texts, pipe_roberta, configs["ICAP_roleplay"])
    del pipe_roberta # 釋放記憶體

    # ------------------------------------------------
    # 4. BGE-Reranker (Cross-Encoder)
    # ------------------------------------------------
    print("⏳ 4/5 正在測試 BGE-Reranker...")
    bge_tokenizer = AutoTokenizer.from_pretrained('BAAI/bge-reranker-large')
    bge_model = AutoModelForSequenceClassification.from_pretrained('BAAI/bge-reranker-large')
    if torch.cuda.is_available():
        bge_model = bge_model.to('cuda')
    results["BGE-Reranker"] = run_bge_reranker(texts, bge_tokenizer, bge_model, configs["ICAP_roleplay"])
    del bge_model, bge_tokenizer
    
    # ------------------------------------------------
    # 5. Multilingual-E5 (Bi-Encoder)
    # ------------------------------------------------
    if HAS_SBERT:
        print("⏳ 5/5 正在測試 Multilingual-E5-large...")
        e5_model = SentenceTransformer('intfloat/multilingual-e5-large')
        results["Multilingual-E5"] = run_e5_bi_encoder(texts, e5_model, configs["ICAP_roleplay"])
        del e5_model
    else:
        print("⚠️ 5/5 未安裝 sentence_transformers，略過 E5 測試。 (pip install sentence-transformers)")

    # ------------------------------------------------
    # 輸出評估報告
    # ------------------------------------------------
    print("\n==================================================")
    print(" 🏆 多模型比較結果 (Multi-Model Benchmark Report)")
    print("==================================================")
    
    for model_name, y_pred in results.items():
        acc = accuracy_score(y_true, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='weighted', zero_division=0)
        
        covered = sum(1 for p in y_pred if p != configs["ICAP_roleplay"]["default_label"])
        cov_rate = (covered / len(y_pred)) * 100
        
        print(f"➤ {model_name}:")
        print(f"   Accuracy : {acc*100:.2f}%")
        print(f"   Coverage : {covered}/{len(y_pred)} ({cov_rate:.1f}%)")
        print(f"   F1 Score : {f1:.3f} (P: {precision*100:.1f}%, R: {recall*100:.1f}%)\n")

if __name__ == "__main__":
    evaluate_all_models()