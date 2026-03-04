import mindspore
import numpy as np
import mindspore
import os
import csv
from mindnlp.transformers import AutoModelForCausalLM, AutoTokenizer
import mindspore.dataset as ds
from mindnlp.peft import LoraConfig, TaskType, get_peft_model
from mindnlp.engine.callbacks import TrainerCallback, TrainerState, TrainerControl
from mindnlp.engine import TrainingArguments, Trainer
mindspore.set_device('Ascend')
model = AutoModelForCausalLM.from_pretrained("./Qwen2.5-0.5B", ms_dtype=mindspore.bfloat16)
tokenizer = AutoTokenizer.from_pretrained("./Qwen2.5-0.5B", ms_dtype=mindspore.bfloat16)
if tokenizer.pad_token_id is None:
    tokenizer.pad_token_id = tokenizer.eos_token_id
    print(f"已自动设置pad_token_id为eos_token_id: {tokenizer.pad_token_id}")

def process_func(_instruction, _input, output):
    """
    将数据集进行预处理（新增类型检查）
    """
    MAX_LENGTH = 1024
    
    # 新增：检查输入字段是否为字符串，避免非字符串导致tokenize异常
    _instruction = str(_instruction).strip() if _instruction is not None else ""
    _input = str(_input).strip() if _input is not None else ""
    output = str(output).strip() if output is not None else ""
    
    # 1. 构建prompt模板（原有逻辑不变）
    prompt_messages = [
        {"role": "user", "content": f"{_instruction}\n{_input}"},
    ]
    prompt_text = tokenizer.apply_chat_template(prompt_messages, tokenize=False, add_generation_prompt=True)
    
    # 2. 构建response文本（原有逻辑不变）
    response_text = f"{output}{tokenizer.eos_token}"
    
    # 3. Tokenize（原有逻辑不变，新增tokenize结果检查）
    prompt_ids = tokenizer(prompt_text, add_special_tokens=False)['input_ids']
    response_ids = tokenizer(response_text, add_special_tokens=False)['input_ids']
    
    # 新增：检查tokenize结果是否为纯整数列表
    if not all(isinstance(id_, int) for id_ in prompt_ids):
        raise ValueError(f"prompt_ids包含非整数元素: {prompt_ids[:10]}...")
    if not all(isinstance(id_, int) for id_ in response_ids):
        raise ValueError(f"response_ids包含非整数元素: {response_ids[:10]}...")
    
    # 4. 拼接input_ids和构建attention_mask（原有逻辑不变）
    input_ids = prompt_ids + response_ids
    attention_mask = [1] * len(input_ids)
    
    # 5. 构建labels（原有逻辑不变）
    labels = [-100] * len(prompt_ids) + response_ids
    
    # 6. 截断（原有逻辑不变）
    if len(input_ids) > MAX_LENGTH:
        input_ids = input_ids[:MAX_LENGTH]
        attention_mask = attention_mask[:MAX_LENGTH]
        labels = labels[:MAX_LENGTH]
        
    # 7. 填充（原有逻辑不变）
    padding_length = MAX_LENGTH - len(input_ids)
    if padding_length > 0:
        input_ids = input_ids + [tokenizer.pad_token_id] * padding_length
        attention_mask = attention_mask + [0] * padding_length
        labels = labels + [-100] * padding_length
    
    # 转换为Numpy数组（原有逻辑不变，新增数组类型检查）
    input_ids = np.array(input_ids, dtype=np.int64)
    attention_mask = np.array(attention_mask, dtype=np.int64)
    labels = np.array(labels, dtype=np.int64)
    
    # 新增：检查数组类型和元素类型
    if input_ids.dtype != np.int64:
        raise TypeError(f"input_ids dtype错误，预期int64，实际{input_ids.dtype}")
    if attention_mask.dtype != np.int64:
        raise TypeError(f"attention_mask dtype错误，预期int64，实际{attention_mask.dtype}")
    if labels.dtype != np.int64:
        raise TypeError(f"labels dtype错误，预期int64，实际{labels.dtype}")
    
    return input_ids, attention_mask, labels

def build_dataset_from_csv(csv_path):
    examples = []
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            instruction = row.get('instruction', '')
            _input = row.get('input', '')
            output = row.get('output', '')
            input_ids, attention_mask, labels = process_func(instruction, _input, output)
            examples.append( (input_ids, attention_mask, labels) )
    return examples

# 构建完训练数据集后添加转换代码
train_dataset_list = build_dataset_from_csv('proceed_df_clean.csv')

train_dataset = ds.GeneratorDataset(
    train_dataset_list,
    column_names=["input_ids", "attention_mask", "labels"]
)


# 配置LoRA
config = LoraConfig(
    task_type=TaskType.CAUSAL_LM, 
    # 指定需要加入LoRA模块的网络层
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    inference_mode=False, # 设置训练模式
    r=8, # Lora 秩
    lora_alpha=32, # Lora alaph，具体作用参见 Lora 原理
    lora_dropout=0.1  # Dropout 比例
)
print("LoraConfig:\n",config)
# 根据上述的lora配置，为模型添加lora部分
model = get_peft_model(model, config)



# 定义训练超参数
args = TrainingArguments(
    # 输出保存路径
    output_dir="./output/DeepSeek_Qwen_1_5B",
    # 训练批大小
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    # 每10个step打印一次日志
    logging_steps=10,
    # 训练epoch数
    num_train_epochs=30,
    # 培训使用：设置最大训练步数，训练到3600步时会自动停止
    # max_steps=3600,

    # 模型权重保存长，100个step保存一次模型权重
    save_steps=100,
    # 学习率
    learning_rate=1e-4
)



class SavePeftModelCallback(TrainerCallback):
    def on_save(
        self,
        args: TrainingArguments,
        state: TrainerState,
        control: TrainerControl,
        **kwargs,
    ):
        PREFIX_CHECKPOINT_DIR = "checkpoint"
        SAFE_WEIGHTS_NAME = "model.safetensors"
        checkpoint_folder = os.path.join(
            args.output_dir, f"{PREFIX_CHECKPOINT_DIR}-{state.global_step}"
        )       

        # 保存adapter权重
        peft_model_path = os.path.join(checkpoint_folder, "adapter_model")
        kwargs["model"].save_pretrained(peft_model_path, safe_serialization=True)

        # remove base model safetensors to free more space
        base_model_path = os.path.join(checkpoint_folder, SAFE_WEIGHTS_NAME)
        os.remove(base_model_path) if os.path.exists(base_model_path) else None

        return control
    
trainer = Trainer(
    model=model,
    args=args,
    train_dataset=train_dataset,
    callbacks=[SavePeftModelCallback],
)
trainer.train()

