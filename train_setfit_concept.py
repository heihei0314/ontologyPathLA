import os
import json
import random
from datasets import Dataset
from setfit import SetFitModel, Trainer, TrainingArguments
from sklearn.metrics import accuracy_score, classification_report

def prepare_few_shot_data(json_filename="test_watson_history.json", shots_per_class=8):
    """從 JSON 中為每個類別抽取指定數量的樣本作為訓練集，其餘為測試集"""
    
    # 💡 核心修正：自動取得目前 Python 腳本所在的資料夾路徑，並與檔名組合
    current_dir = os.path.dirname(os.path.abspath(__file__))
    json_path = os.path.join(current_dir, json_filename)
    
    print(f"📂 正在讀取資料集: {json_path}")
    
    # 加入錯誤處理，讓報錯更清楚
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"找不到檔案，請確認 {json_path} 是否真的存在！")
        
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    # 將資料依據 ICAP 標籤進行分組
    grouped_data = {}
    for item in data:
        text = item.get("text", "").strip()
        label = item.get("ground_truth") #get the label
        
        if text and label:
            label_str = str(label[0]) if isinstance(label, list) else str(label)
            if label_str not in grouped_data:
                grouped_data[label_str] = []
            grouped_data[label_str].append(text)

    train_texts, train_labels = [], []
    test_texts, test_labels = [], []

    # 進行資料分割 (抽取 Shots)
    for label, texts in grouped_data.items():
        random.shuffle(texts)
        # 如果該類別資料量大於設定的 shot 數，則進行分割
        actual_shots = min(shots_per_class, len(texts) - 1) 
        
        train_texts.extend(texts[:actual_shots])
        train_labels.extend([label] * actual_shots)
        
        test_texts.extend(texts[actual_shots:])
        test_labels.extend([label] * (len(texts) - actual_shots))

    print(f"📊 分割完成！訓練集數量: {len(train_texts)} | 測試集數量: {len(test_texts)}")
    return train_texts, train_labels, test_texts, test_labels

def main():
    # 1. 準備資料
    # 設定每個類別抽取 5 句進行訓練
    train_x, train_y, test_x, test_y = prepare_few_shot_data(shots_per_class=5)
    
    train_dataset = Dataset.from_dict({"text": train_x, "label": train_y})
    
    # 2. 載入 SetFit 基底模型
    print("\n⏳ 載入基底模型 (paraphrase-mpnet-base-v2)...")
    model = SetFitModel.from_pretrained("sentence-transformers/paraphrase-mpnet-base-v2")
    
    # 3. 設定訓練參數
    args = TrainingArguments(
        batch_size=16,
        num_epochs=3, 
        evaluation_strategy="no",
        save_strategy="no"
    )
    
    # 4. 初始化 Trainer 並開始訓練
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=train_dataset,
    )
    
    print("\n🚀 開始 Few-Shot 微調訓練 (Contrastive Learning)...")
    trainer.train()
    
    # 5. 進行測試與評估
    print("\n🧠 模型推論中...")
    y_pred = model.predict(test_x)
    
    print("\n==================================================")
    print(" 🏆 SetFit 微調模型評估報告 (真實對話驗證)")
    print("==================================================")
    print(f"Accuracy : {accuracy_score(test_y, y_pred)*100:.2f}%\n")
    print(classification_report(test_y, y_pred, zero_division=0))
    
    # 6. (可選) 儲存模型供未來後端 API 使用
    model.save_pretrained("./backend/models/setfit-concept-model")
    print("💾 模型已儲存至 ./backend/models/setfit-concept-model")

if __name__ == "__main__":
    main()