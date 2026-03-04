import mindspore
import pandas as pd
from mindnlp.transformers import AutoModelForCausalLM, AutoTokenizer
from mindnlp.peft import PeftModel

# 1. 加载基础模型和分词器（需与微调时使用的基础模型一致）
base_model_path = "./Qwen2.5-0.5B"  # 基础模型路径
model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    ms_dtype=mindspore.bfloat16,  # 保持与微调时一致的数据类型
    device_map="auto"  # 自动分配设备
)
tokenizer = AutoTokenizer.from_pretrained(base_model_path)
if tokenizer.pad_token_id is None:
    tokenizer.pad_token_id = tokenizer.eos_token_id

# 2. 加载LoRA微调后的适配器权重
peft_model_path = "./output/DeepSeek_Qwen_1_5B/checkpoint-600/adapter_model"  # 替换为实际的checkpoint路径
model = PeftModel.from_pretrained(model, peft_model_path)

# 3. 合并基础模型与LoRA权重（推理时推荐，可提升速度）
model = model.merge_and_unload()

# 4. 导入数据集测试微调效果
test_data = pd.read_csv('proceed_df_clean.csv')

# 存储结果的列表
results = []

# 5. 遍历数据集进行推理
for idx, row in test_data.iterrows():
    try:
        # 构建prompt
        prompt = f"instruction:{row['instruction']}input:{row['input']}"
        
        # 构建聊天消息
        messages = [
            {"role": "user", "content": prompt},
        ]
        
        # 处理输入
        input_text = tokenizer.apply_chat_template(
            messages, 
            tokenize=False, 
            add_generation_prompt=True, 
            enable_thinking=False, 
            add_generate=True
        )
        
        inputs = tokenizer(input_text, return_tensors="ms")
        
        # 模型推理
        outputs = model.generate(
            **inputs, 
            temperature=1.0, 
            max_new_tokens=256, 
            do_sample=True
        )
        
        # 解码结果
        result = tokenizer.decode(outputs[0])
        
        # 保存结果（可根据需要截取实际回答部分）
        results.append({
            'index': idx,
            'instruction': row['instruction'],
            'input': row['input'],
            'output': result
        })
        
        # 打印进度
        if (idx + 1) % 10 == 0:
            print(f"已处理 {idx + 1}/{len(test_data)} 条数据")
            
    except Exception as e:
        print(f"处理第 {idx} 条数据时出错: {str(e)}")
        results.append({
            'index': idx,
            'instruction': row['instruction'],
            'input': row['input'],
            'output': f"Error: {str(e)}"
        })

# 6. 保存结果到CSV文件
output_df = pd.DataFrame(results)
output_df.to_csv('inference_results.csv', index=False, encoding='utf-8-sig')
print("推理完成，结果已保存到 inference_results.csv")