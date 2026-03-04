import pandas as pd
import numpy as np
import re
from tqdm import tqdm
import json
import argparse
from pathlib import Path
import logging
from typing import List, Dict, Optional, Any
from mindnlp.transformers import AutoTokenizer

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DatasetAnalyzer:
    def __init__(self, input_path: str, output_path: Optional[str] = None, max_length: int = 1024,
                 tokenizer_name: str = "Qwen2.5-0.5B"):  # 新增参数
        """
        初始化数据集分析器
        :param input_path: 输入CSV文件路径
        :param output_path: 输出清理后的CSV文件路径，默认在输入路径后加_clean
        :param max_length: 内容最大长度限制
        :param tokenizer_name: 用于计算tokens的预训练模型名
        """
        self.input_path = Path(input_path)
        if not self.input_path.exists():
            raise FileNotFoundError(f"输入文件不存在: {self.input_path}")
            
        if output_path:
            self.output_path = Path(output_path)
            self.output_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            self.output_path = self.input_path.parent / f"{self.input_path.stem}_clean{self.input_path.suffix}"
        
        # 初始化数据存储
        self.data: Optional[pd.DataFrame] = None
        self.issues: Dict[str, Any] = {
            "missing_columns": [],
            "empty_values": {},
            "invalid_format": [],
            "excessive_length": [],
            "duplicates": []
        }
        
        # 新增：tokens统计存储
        self.token_stats: Dict[str, Any] = {
            "instruction": {"max": 0, "min": float('inf'), "avg": 0.0, "total": 0},
            "input": {"max": 0, "min": float('inf'), "avg": 0.0, "total": 0},
            "output": {"max": 0, "min": float('inf'), "avg": 0.0, "total": 0},
            "combined": {"max": 0, "min": float('inf'), "avg": 0.0, "total": 0}
        }
        
        # 基本配置
        self.required_columns = ['instruction', 'input', 'output']
        self.max_length = max_length
        self.length_buffer_ratio = 0.5
        
        # 新增：初始化分词器
        self.tokenizer = AutoTokenizer.from_pretrained(tokenizer_name)

    def load_data(self) -> bool:
        """加载数据集并检查基本格式"""
        try:
            encodings = ['utf-8', 'latin-1', 'gbk']
            for encoding in encodings:
                try:
                    self.data = pd.read_csv(self.input_path, encoding=encoding)
                    logger.info(f"成功加载数据集，共 {len(self.data)} 条记录，使用编码: {encoding}")
                    break
                except UnicodeDecodeError:
                    continue
            else:
                logger.error("所有编码尝试均失败，无法加载数据")
                return False
            
            missing = [col for col in self.required_columns if col not in self.data.columns]
            if missing:
                self.issues["missing_columns"] = missing
                logger.warning(f"缺少必要列: {missing}")
                return False
            return True
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}", exc_info=True)
            return False

    # 新增：计算tokens统计信息
    def calculate_token_stats(self) -> None:
        """计算各字段的tokens统计信息（最大、最小、平均）"""
        if self.data is None:
            return
            
        total_rows = len(self.data)
        if total_rows == 0:
            logger.warning("数据为空，无法计算tokens统计")
            return
            
        logger.info("开始计算tokens统计信息...")
        
        for idx, row in tqdm(self.data.iterrows(), total=total_rows, desc="计算tokens"):
            try:
                # 计算每个字段的tokens数量
                instr_tokens = len(self.tokenizer.tokenize(str(row['instruction'])))
                input_tokens = len(self.tokenizer.tokenize(str(row['input'])))
                output_tokens = len(self.tokenizer.tokenize(str(row['output'])))
                combined_tokens = instr_tokens + input_tokens + output_tokens
                
                # 更新instruction统计
                self.token_stats["instruction"]["total"] += instr_tokens
                if instr_tokens > self.token_stats["instruction"]["max"]:
                    self.token_stats["instruction"]["max"] = instr_tokens
                if instr_tokens < self.token_stats["instruction"]["min"]:
                    self.token_stats["instruction"]["min"] = instr_tokens
                    
                # 更新input统计
                self.token_stats["input"]["total"] += input_tokens
                if input_tokens > self.token_stats["input"]["max"]:
                    self.token_stats["input"]["max"] = input_tokens
                if input_tokens < self.token_stats["input"]["min"]:
                    self.token_stats["input"]["min"] = input_tokens
                    
                # 更新output统计
                self.token_stats["output"]["total"] += output_tokens
                if output_tokens > self.token_stats["output"]["max"]:
                    self.token_stats["output"]["max"] = output_tokens
                if output_tokens < self.token_stats["output"]["min"]:
                    self.token_stats["output"]["min"] = output_tokens
                    
                # 更新combined统计
                self.token_stats["combined"]["total"] += combined_tokens
                if combined_tokens > self.token_stats["combined"]["max"]:
                    self.token_stats["combined"]["max"] = combined_tokens
                if combined_tokens < self.token_stats["combined"]["min"]:
                    self.token_stats["combined"]["min"] = combined_tokens
                    
            except Exception as e:
                logger.error(f"计算tokens时出错 (索引 {idx}): {str(e)}")
        
        # 计算平均值
        self.token_stats["instruction"]["avg"] = self.token_stats["instruction"]["total"] / total_rows
        self.token_stats["input"]["avg"] = self.token_stats["input"]["total"] / total_rows
        self.token_stats["output"]["avg"] = self.token_stats["output"]["total"] / total_rows
        self.token_stats["combined"]["avg"] = self.token_stats["combined"]["total"] / total_rows
        
        # 处理可能的0值（如果所有记录都是空的）
        for field in self.token_stats:
            if self.token_stats[field]["min"] == float('inf'):
                self.token_stats[field]["min"] = 0
                
        logger.info(self.token_stats)
        logger.info("tokens统计信息计算完成")


    def check_empty_values(self) -> None:
        """检查并记录空值"""
        if self.data is None:
            return
            
        for col in self.required_columns:
            empty_mask = self.data[col].isna() | (self.data[col].astype(str).str.strip() == "")
            empty_count = empty_mask.sum()
            if empty_count > 0:
                self.issues["empty_values"][col] = {
                    "count": int(empty_count),
                    "indices": self.data[empty_mask].index.tolist()
                }
                logger.warning(f"发现 {empty_count} 条空值记录在列 {col}")

    def check_format_issues(self) -> None:
        """检查格式问题，如特殊字符、不完整句子等"""
        if self.data is None:
            return
            
        format_issues = []
        problematic_patterns = [
            (r'[^\w\s,.!?;:\'\"()\[\]]{3,}', "连续三个以上特殊字符"),
            (r'<[^>]*$', "不完整的HTML标签"),
            (r'http[s]?://\S+', "包含URL"),
            (r'\s{5,}', "过多空格(5个以上)")
        ]
        
        for idx, row in tqdm(self.data.iterrows(), total=len(self.data), desc="检查格式问题"):
            for col in self.required_columns:
                content = str(row[col])
                for pattern, desc in problematic_patterns:
                    if re.search(pattern, content):
                        format_issues.append({
                            "index": idx,
                            "column": col,
                            "issue": desc,
                            "pattern": pattern,
                            "content": (content[:100] + "...") if len(content) > 100 else content
                        })
                        break
                        
        self.issues["invalid_format"] = format_issues
        logger.warning(f"发现 {len(format_issues)} 条格式问题记录")

    def check_length_issues(self) -> None:
        """检查过长的记录"""
        if self.data is None:
            return
            
        length_issues = []
        max_allowed_length = self.max_length * (1 + self.length_buffer_ratio)
        
        for idx, row in tqdm(self.data.iterrows(), total=len(self.data), desc="检查长度问题"):
            try:
                instruction_len = len(str(row['instruction']))
                input_len = len(str(row['input']))
                output_len = len(str(row['output']))
                combined_length = instruction_len + input_len + output_len
                
                if combined_length > max_allowed_length:
                    length_issues.append({
                        "index": idx,
                        "total_length": combined_length,
                        "max_allowed": int(max_allowed_length),
                        "instruction_length": instruction_len,
                        "input_length": input_len,
                        "output_length": output_len
                    })
            except Exception as e:
                logger.error(f"检查长度时出错 (索引 {idx}): {str(e)}")
                
        self.issues["excessive_length"] = length_issues
        logger.warning(f"发现 {len(length_issues)} 条过长记录")

    def check_duplicates(self) -> None:
        """检查重复记录"""
        if self.data is None:
            return
            
        duplicates = self.data[self.data.duplicated(keep='first')]
        if not duplicates.empty:
            self.issues["duplicates"] = duplicates.index.tolist()
            logger.warning(f"发现 {len(duplicates)} 条重复记录")

    def clean_data(self) -> bool:
        """清理数据，修复可修复的问题"""
        if self.data is None:
            return False
            
        cleaned_data = self.data.copy()
        original_count = len(cleaned_data)
        
        # 1. 处理空值：填充空字符串
        for col in self.required_columns:
            if col in self.issues["empty_values"]:
                cleaned_data[col] = cleaned_data[col].fillna("").astype(str).str.strip()
                logger.info(f"已处理列 {col} 的空值问题")
        
        # 2. 处理格式问题：移除多余特殊字符
        for issue in self.issues["invalid_format"]:
            try:
                col = issue["column"]
                idx = issue["index"]
                content = str(cleaned_data.at[idx, col])
                
                content = re.sub(r'[^\w\s,.!?;:\'\"()\[\]]{3,}', ' ', content)
                content = re.sub(r'\s{2,}', ' ', content).strip()
                
                cleaned_data.at[idx, col] = content
            except Exception as e:
                logger.error(f"处理格式问题时出错 (索引 {idx}, 列 {col}): {str(e)}")
        
        # 3. 处理过长记录：优先截断output部分，再考虑input
        for issue in self.issues["excessive_length"]:
            try:
                idx = issue["index"]
                current_length = issue["total_length"]
                excess = current_length - self.max_length
                
                if excess <= 0:
                    continue
                    
                output = str(cleaned_data.at[idx, 'output'])
                if len(output) > excess:
                    cleaned_data.at[idx, 'output'] = output[:-excess].strip() + "..."
                else:
                    remaining_excess = excess - len(output)
                    input_str = str(cleaned_data.at[idx, 'input'])
                    if len(input_str) > remaining_excess:
                        cleaned_data.at[idx, 'input'] = input_str[:-remaining_excess].strip() + "..."
                    else:
                        remaining_excess2 = remaining_excess - len(input_str)
                        instruction = str(cleaned_data.at[idx, 'instruction'])
                        if len(instruction) > remaining_excess2:
                            cleaned_data.at[idx, 'instruction'] = instruction[:-remaining_excess2].strip() + "..."
                        else:
                            logger.warning(f"无法完全截断过长记录 (索引 {idx})，内容总长度超出限制过多")
            except Exception as e:
                logger.error(f"处理过长记录时出错 (索引 {idx}): {str(e)}")
        
        # 4. 移除重复记录
        if self.issues["duplicates"]:
            cleaned_data = cleaned_data.drop(self.issues["duplicates"])
            logger.info(f"已移除 {len(self.issues['duplicates'])} 条重复记录")
        
        # 重置索引
        cleaned_data = cleaned_data.reset_index(drop=True)
        
        # 保存清理后的数据
        try:
            cleaned_data.to_csv(self.output_path, index=False, encoding='utf-8')
            logger.info(
                f"已保存清理后的数据集到 {self.output_path}，"
                f"共 {len(cleaned_data)} 条记录 (原始: {original_count}, "
                f"减少: {original_count - len(cleaned_data)})"
            )
            return True
        except Exception as e:
            logger.error(f"保存清理后的数据失败: {str(e)}", exc_info=True)
            return False

    def generate_report(self) -> Dict[str, Any]:
        """生成分析报告，包含新增的tokens统计"""
        if self.data is None:
            logger.warning("没有数据可生成报告")
            return {}
            
        report = {
            "总记录数": len(self.data),
            "问题汇总": {
                "缺少必要列": len(self.issues["missing_columns"]),
                "空值记录": sum(v["count"] for v in self.issues["empty_values"].values()),
                "格式问题记录": len(self.issues["invalid_format"]),
                "过长记录": len(self.issues["excessive_length"]),
                "重复记录": len(self.issues["duplicates"])
            },
            # 新增：tokens统计信息
            "tokens统计": self.token_stats,
            "详细问题": self.issues,
            "清理后记录数": len(pd.read_csv(self.output_path)) if self.output_path.exists() else 0
        }
        
        report_path = self.input_path.parent / f"{self.input_path.stem}_report.json"
        try:
            with open(report_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            logger.info(f"已生成分析报告到 {report_path}")
            return report
        except Exception as e:
            logger.error(f"生成报告失败: {str(e)}", exc_info=True)
            return {}

    def run(self) -> None:
        """运行完整的分析和清理流程，包含tokens统计"""
        logger.info("开始数据集分析...")
        try:
            if not self.load_data():
                logger.error("数据加载失败，无法继续分析")
                return
                
            if self.issues["missing_columns"]:
                logger.error("存在缺少的必要列，无法继续处理")
                self.generate_report()
                return
                
            self.check_empty_values()
            self.check_format_issues()
            self.check_length_issues()
            self.check_duplicates()
            self.calculate_token_stats()  # 新增：计算tokens统计
            
            self.generate_report()
            self.clean_data()
            
            logger.info("数据集分析和清理完成！")
        except Exception as e:
            logger.error(f"分析过程中发生错误: {str(e)}", exc_info=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='数据集有效性验证和错误排除工具')
    parser.add_argument('--input', type=str, required=True, help='输入CSV文件路径')
    parser.add_argument('--output', type=str, help='输出清理后的CSV文件路径')
    parser.add_argument('--max-length', type=int, default=1024, help='内容最大长度限制，默认1024')
    parser.add_argument('--tokenizer', type=str, default="bert-base-chinese", 
                      help='用于计算tokens的预训练模型名，默认bert-base-chinese')  # 新增参数
    
    args = parser.parse_args()
    
    try:
        analyzer = DatasetAnalyzer(args.input, args.output, args.max_length, args.tokenizer)
        analyzer.run()
    except Exception as e:
        logger.error(f"程序运行失败: {str(e)}", exc_info=True)
        exit(1)