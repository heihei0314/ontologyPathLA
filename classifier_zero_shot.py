def zero_shot_classify(text, classifier_pipeline, config):
    """
    通用 Zero-Shot 分類器
    :param config: 包含 'candidates', 'dummy', 'zs_template', 'zs_threshold', 'mapping', 'default_label'
    """
    default_label = config.get("default_label", "Unidentified")
    
    if not classifier_pipeline or len(text.strip()) < 5:
        return default_label

    cands = config["candidates"] + [config["dummy"]]
    try:
        res = classifier_pipeline(
            text, 
            candidate_labels=cands, 
            hypothesis_template=config["zs_template"]
        )
        
        # 門檻與 Dummy 防禦機制
        if res['labels'][0] == config["dummy"] or res['scores'][0] < config["zs_threshold"]:
            return default_label
            
        # 若有 Mapping 則轉換 (如 SRL)，否則直接回傳 (如 Concept)
        mapping = config.get("mapping", {})
        if mapping:
            return mapping.get(res['labels'][0], default_label)
        return res['labels'][0]
        
    except Exception as e:
        print(f"Zero-Shot Error: {e}")
        return default_label