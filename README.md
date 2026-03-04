# 基于MindSpore+MindNLP的通用信息抽取微调任务
* 特点：根据定义的Python类指导LLM从非结构化文本中抽取结构化信息
* 运行效果展示
![运行时截图](resource/running.png)
## 快速启动
```
cd openie
pip install -r requirements.txt
modelscope download --model Qwen/Qwen2.5-0.5B --local_dir ./Qwen2.5-0.5B
python app-mindspore.py
```
`app-mindspore.py`是基于`Gradio`框架快速构建的前端页面，默认地址为`localhost:7860`<br>
前端页面支持用户输入待抽取的非结构化文本，可选择预定义的抽取标签或自定义抽取，**选择自定义抽取需要输入标准Python类定义，后端会校验有效性**，点击提交后可抽取结构化文本。
## 微调介绍
### 版本说明
```
mindspore=2.6.0
mindnlp=0.4.0
```
### 基座模型
```
qwwen2.5-0.5B
```
### 微调细节
微调代码位于`finetune.py`文件，微调总体流程如下:<br>
1. 设置运行环境为`Ascend`
```
mindspore.set_device('Ascend')
``` 
2. 导入基座模型
```
model = AutoModelForCausalLM.from_pretrained("./Qwen2.5-0.5B", ms_dtype=mindspore.bfloat16) #必须是bfloat16，float16会出现溢出
tokenizer = AutoTokenizer.from_pretrained("./Qwen2.5-0.5B", ms_dtype=mindspore.bfloat16)
```
3. 数据预处理<br>
核心函数是`process_func`处理流程：构建Prompt->Tokenize->Mask Attention->截断->填充<br>
3.1 数据集介绍<br>
数据集位于`train_clean.csv`，共三个字段：
    - `instruction`:指令
    - `input`:用户输入
    - `output`:期望输出<br> 

示例：
    
    你是命名实体识别的专家。请从输入中提取与模式定义schema匹配的实体。如果不存在该类型的实体，请返回一个空列表。请以JSON字符串格式回应。
    class Society(BaseModel):
        describe: str = Field(description='描述')
        label: str = Field(description='标签',default='Society')
        cn_name: str = Field(description='中文名称')
        en_name: str = Field(description='英文名称')
        attribute: str = Field(description='属性')
        original_name: str = Field(description='原版名称')
        status: str = Field(description='现状')
        abbreviation: str = Field(description='简称')
        purpose: str = Field(description='作用')
    ",
    3C认证，全称为“中国强制性产品认证”（China Compulsory Certification，英文缩写CCC），是中国政府为保护消费者人身安全和国家安全、加强产品质量管理而实施的一种产品合格评定制度。作为强制性认证标志，它主要适用于在中国市场销售的相关产品，涵盖电子设备、家用电器、汽车零部件等多个领域。该认证通过严格的技术标准和审核流程，确保产品符合国家规定的安全与质量要求，是产品进入中国市场的重要准入条件之一，具有法律强制性和社会公益性。,
    "```json
    [
    {
        ""describe"": ""中国强制性产品认证，是中国政府为保护消费者人身安全和国家安全、加强产品质量管理而实施的一种产品合格评定制度"",
        ""label"": ""Society"",
        ""cn_name"": ""3C认证"",
        ""en_name"": ""China Compulsory Certification"",
        ""attribute"": ""强制性认证标志"",
        ""original_name"": ""中国强制性产品认证"",
        ""status"": ""实施中"",
        ""abbreviation"": ""CCC"",
        ""purpose"": ""保护消费者人身安全和国家安全、加强产品质量管理，确保产品符合国家规定的安全与质量要求，是产品进入中国市场的重要准入条件""
    }
    ]

     

4. Lora配置
```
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
```
5. Trainer配置
```
# 定义训练超参数
args = TrainingArguments(
    # 输出保存路径
    output_dir="./output/DeepSeek_Qwen_1_5B",
    # 训练批大小
    per_device_train_batch_size=2,
    gradient_accumulation_steps=8,
    # 每100个step打印一次日志
    logging_steps=10,
    # # 训练epoch数
    num_train_epochs=3,
    # 培训使用：设置最大训练步数，训练到3600步时会自动停止
    # max_steps=3600,

    # 模型权重保存长，100个step保存一次模型权重
    save_steps=100,
    # 学习率
    learning_rate=1e-4
)
```
6. 模型训练
![训练时截图](resource/finetuning.png)
## 推理细节
推理文件位于`reason.py`文件，具体流程如下：<br>
1. 导入模型
2. 导入微调参数
3. 导入数据集
4. 验证微调效果