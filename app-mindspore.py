# 添加日志相关的导入
from string import Template
import logging
import os
import re
import time
import random
import json
import inspect
import ast
from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from pydantic import create_model

import gradio as gr
import mindspore
from langchain_core.callbacks.base import BaseCallbackHandler
from mindnlp.transformers import AutoModelForCausalLM, AutoTokenizer
from mindnlp.peft import PeftModel

from custom_schema import Schemas

mindspore.set_device('Ascend')

# 设置日志记录
log_folder = "logs"
os.makedirs(log_folder, exist_ok=True)

# 配置日志记录器
logger = logging.getLogger('model_output')
logger.setLevel(logging.INFO)

# 创建文件处理器
log_file_path = os.path.join(log_folder, "model_output.log")
file_handler = logging.FileHandler(log_file_path, encoding='utf-8')
file_handler.setLevel(logging.INFO)

# 创建日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)

# 添加处理器到日志记录器
logger.addHandler(file_handler)

# 加载微调后的模型和分词器
base_model_path = "./Qwen2.5-0.5B"  # 基础模型路径
peft_model_path = "./output/DeepSeek_Qwen_1_5B/checkpoint-600/adapter_model"  # LoRA适配器路径

# 加载基础模型
model = AutoModelForCausalLM.from_pretrained(
    base_model_path,
    ms_dtype=mindspore.bfloat16,
)

# 加载LoRA适配器并合并
model = PeftModel.from_pretrained(model, peft_model_path)
model = model.merge_and_unload()  # 合并权重以提高推理速度

# 加载分词器
tokenizer = AutoTokenizer.from_pretrained(base_model_path)
if tokenizer.pad_token_id is None:
    tokenizer.pad_token_id = tokenizer.eos_token_id


class SaveModelOutput(BaseCallbackHandler):
    """使用logging模块记录模型输出"""
    
    def __init__(self):
        """初始化回调处理器"""
        self.current_run_id = None
        self.current_input = None
        self.current_output = None
        self.start_time = None

    def on_llm_start(
            self,
            serialized: Dict[str, Any],
            prompts: List[str],
            **kwargs: Any
    ) -> None:
        """模型开始运行时被调用"""
        self.current_run_id = kwargs.get("run_id", f"run_{int(time.time())}")
        self.current_input = prompts[0] if prompts else ""
        self.start_time = time.time()
        logger.info(f"Model start - Run ID: {self.current_run_id}")

    def on_llm_end(
            self,
            response: Any,
            **kwargs: Any
    ) -> None:
        """模型运行结束时被调用"""
        self.current_output = response
        # 计算执行时间
        execution_time = time.time() - self.start_time
        
        # 使用logging模块记录日志
        logger.info(f"Model end - Run ID: {self.current_run_id} - "
                   f"Input: {self.current_input} - "
                   f"Output: {self.current_output} - "
                   f"Execution time: {execution_time:.2f}s")
        
        # 重置状态
        self.current_run_id = None
        self.current_input = None
        self.current_output = None
        self.start_time = None


def extract_code_block(content):
    """
    提取代码块内容
    :param content: 输入内容
    :return: 提取的代码块内容
    """
    if "```json" in content:
        pattern = r'```json(.*?)```'
    elif "```" in content:
        pattern = r'```(.*?)```'
    else:
        return content
    matches = re.findall(pattern, content, re.DOTALL)

    if matches:
        # 返回第一个匹配到的代码块内容
        return matches[0].strip()
    return content


def _annotation_to_type(node: ast.AST):
    if isinstance(node, ast.Name):
        if node.id in {"str","int","float","bool"}:
            return eval(node.id)
        return node.id
    if isinstance(node, ast.Subscript):
        base = node.value
        arg = node.slice
        inner = _annotation_to_type(arg)
        if isinstance(base, ast.Name) and base.id in {"List","list"}:
            return List[inner] if not isinstance(inner, str) else List[Any]
        if isinstance(base, ast.Name) and base.id == "Optional":
            return Optional[inner] if not isinstance(inner, str) else Optional[Any]
        return Any
    return Any

def parse_user_models(code_text: str) -> List[type]:
    tree = ast.parse(code_text)
    specs = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            cls_name = node.name
            fields: Dict[str, tuple] = {}
            for n in node.body:
                if isinstance(n, ast.AnnAssign) and isinstance(n.target, ast.Name):
                    fname = n.target.id
                    anno = n.annotation
                    t = _annotation_to_type(anno)
                    fields[fname] = (t, None)
            specs.append((cls_name, fields))
    built: Dict[str, type] = {}
    changed = True
    while changed:
        changed = False
        for cls_name, fields in specs:
            if cls_name in built:
                continue
            ready = True
            resolved: Dict[str, tuple] = {}
            for fname, (t, default) in fields.items():
                if isinstance(t, str):
                    if t in built:
                        resolved[fname] = (built[t], default)
                    else:
                        ready = False
                        break
                else:
                    resolved[fname] = (t, default)
            if ready:
                model = create_model(cls_name,** resolved)
                built[cls_name] = model
                changed = True
    if len(built) != len(specs):
        raise ValueError("未能解析所有类，请检查类型引用是否正确")
    return [built[name] for name, _ in specs]

def extract_entities(text, options, schema_mode: str = "预置", custom_schema_code: Optional[str] = None):
    if not text or not str(text).strip():
        error_msg = {"role":"assistant","content":"请输入待抽取的文本"}
        return [error_msg]
    schema_texts: List[str] = []
    if schema_mode == "预置":
        if not options:
            error_msg = {"role":"assistant","content":"请选择一个选项"}
            return [error_msg]
        for option in options:
            schema = Schemas[option]
            try:
                schema_texts.append(inspect.getsource(schema))
            except Exception:
                schema_texts.append(schema.__name__)
    else:
        if not custom_schema_code:
            error_msg = {"role":"assistant","content":"请在自定义模式下输入Python类定义"}
            return [error_msg]
        try:
            ast.parse(custom_schema_code)
        except SyntaxError as e:
            error_msg = {"role":"assistant","content":f"自定义类定义语法错误: {e}"}
            return [error_msg]
        schema_texts.append(custom_schema_code)
        if options:
            for option in options:
                schema = Schemas[option]
                try:
                    schema_texts.append(inspect.getsource(schema))
                except Exception:
                    schema_texts.append(schema.__name__)
    extract_template = Template(
        """请根据以下Python类定义（Pydantic BaseModel风格）从输入文本中抽取信息。仅返回一个严格的JSON对象，不要其他内容。
        类定义：
        ${schema}
        输入文本：
        ${input}
        """
    )
    prompt = extract_template.safe_substitute(schema="\n\n".join(schema_texts), input=text)
    
    # 处理回调
    callback = SaveModelOutput()
    callback.on_llm_start({}, [prompt])
    
    try:
        # 构建聊天消息
        messages = [{"role": "user", "content": prompt}]
        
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
            temperature=0.0,  # 保持确定性输出
            max_new_tokens=512, 
            do_sample=False
        )
        
        # 解码结果
        rsp_content = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # 提取实际回答内容（去除prompt部分）
        if "assistant" in rsp_content:
            rsp_content = rsp_content.split("assistant")[-1].strip()
    except Exception as e:
        rsp_content = f"推理错误: {str(e)}"
    
    # 完成回调
    callback.on_llm_end(rsp_content)
    
    chat_history = [
        {"role": "user", "content": prompt},
        {"role": "assistant", "content": rsp_content}
    ]
    return chat_history

def schema_display(options:list):
    extract_schemas = [Schemas[option] for option in options]
    parts = []
    for schema in extract_schemas:
        try:
            parts.append(inspect.getsource(schema))
        except Exception:
            parts.append(schema.__name__)
    return "\n\n".join(parts)

def filter_options(search_text):
    """根据搜索文本过滤选项"""
    all_options = list(Schemas.keys())
    if not search_text:
        return gr.update(choices=all_options)
    
    # 进行模糊匹配，支持中文搜索
    filtered_options = [option for option in all_options if search_text.lower() in option.lower()]
    return gr.update(choices=filtered_options)

def random_generate_text():
    """随机生成文本"""
    data = []
    with open("model_outputs.jsonl","r",encoding="utf-8") as f:
        for line in f:
            data.append(json.loads(line))
    if not data:
        return "未找到示例数据"
    pos = random.randint(0,len(data)-1)
    while "标签" not in data[pos]["source"]["entity_info"]:
        pos = random.randint(0, len(data) - 1)
    text = str(data[pos]["output"])
    label = [data[pos]["source"]["entity_info"]["标签"]]
    return text,label

with gr.Blocks() as demo:
    gr.Markdown("# 通用信息抽取")
    
    # 添加自定义CSS样式
    demo.load(None, None, None, js="""
    () => {
        const style = document.createElement('style');
        style.textContent = `
main.app { background: #f6f8fb; }
main.app .contain { max-width: 1200px; margin: 0 auto; padding: 16px; }
.row { gap: 16px; }
.column { gap: 12px; }

.block { border-color: #e6eaef; border-radius: 10px; box-shadow: 0 2px 8px rgba(24,39,75,0.06); }
.prose h1 { font-size: 24px; line-height: 32px; margin: 0 0 8px; }
.prose, label span { color: #3c4555; }

.container.show_textbox_border textarea { border: 1px solid #d7dde6; border-radius: 8px; }
.container.show_textbox_border textarea:focus { outline: none; box-shadow: 0 0 0 3px rgba(99,156,255,0.2); border-color: #639cff; }

.codemirror-wrapper, .svelte-j0zqjt + .empty { background: #f3f6fa; border-radius: 8px; }

.checkbox-group-scroll { max-height: 200px; overflow-y: auto; border: 1px solid #e6eaef; border-radius: 10px; padding: 10px; }
.checkbox-group-scroll label { line-height: 1.6; }

button.svelte-o34uqh { border-radius: 8px; transition: all .2s ease-in-out; }
#component-12 { background: #639cff; color: #fff; }
#component-12:hover { background: #4f86e7; }

.bubble.user-row .message { background: #fff; border-radius: 10px; box-shadow: 0 1px 4px rgba(24,39,75,0.08); }
.bubble.bot-row .message { background: #f9fbff; border-radius: 10px; box-shadow: 0 1px 4px rgba(24,39,75,0.06); }

@media (max-width: 768px) {
  main.app .contain { padding: 8px; }
  .row { gap: 8px; }
  button.svelte-o34uqh { width: 100%; }
}
        `;
        document.head.appendChild(style);
    }
    """)
    
    with gr.Row():
        with gr.Column():
            text_input = gr.Textbox(label="输入文本",
                                    placeholder="请输入待抽取的文本",
                                    lines=5)
            with gr.Group():
                # 添加搜索框用于过滤选项
                search_input = gr.Textbox(
                    label="搜索选项",
                    placeholder="输入关键词搜索选项..."
                )
                checkbox_group = gr.CheckboxGroup(
                    choices=list(Schemas.keys()),
                    label="选择选项",
                    interactive=True
                )
                # 添加CSS类以支持滚动
                checkbox_group.elem_classes = ["checkbox-group-scroll"]
            schema_mode = gr.Radio(choices=["预置","自定义"], value="预置", label="Schema模式")
            custom_schema_input = gr.Code(label="Schema", language="python")
            with gr.Row():
                submit_btn = gr.Button("提交")
                clear_btn = gr.ClearButton(components=[text_input, checkbox_group, search_input, custom_schema_input], value="清空")
                gen_btn = gr.Button("随机生成")
        with gr.Column():
            chatbot_output = gr.Chatbot(label="输出结果",
                                        height=500)
    
    # 知识图谱组件
    with gr.Row():
        gr.Markdown("## Schema")
    with gr.Row():
        code_block = gr.Code(label="schema", language="python")
    
    # 设置事件处理
    submit_btn.click(
        fn=extract_entities,
        inputs=[text_input, checkbox_group, schema_mode, custom_schema_input],
        outputs=chatbot_output
    )

    # 复选框改变事件处理
    checkbox_group.change(
        fn=schema_display,
        inputs=checkbox_group,
        outputs=code_block
    )

    # 搜索框事件处理
    search_input.change(
        fn=filter_options,
        inputs=search_input,
        outputs=checkbox_group
    )

    def show_custom_schema(mode, code):
        return code if mode == "自定义" else ""

    schema_mode.change(
        fn=show_custom_schema,
        inputs=[schema_mode, custom_schema_input],
        outputs=code_block
    )


    # 支持回车提交
    text_input.submit(
        fn=extract_entities,
        inputs=[text_input, checkbox_group, schema_mode, custom_schema_input],
        outputs=chatbot_output
    )

    # 随机生成按钮点击事件处理
    gen_btn.click(
        fn=random_generate_text,
        inputs=[],
        outputs=[text_input,checkbox_group]
    )

if __name__ == "__main__":
    demo.launch(share=True)