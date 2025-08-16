"""
PDF分析器 - 使用Nougat进行深度PDF文档分析
集成arXiv下载和Nougat OCR分析，提取详细的文档结构和内容
"""

import os
import re
import json
import logging
import tempfile
import subprocess
from pathlib import Path
from typing import List, Dict, Optional, Tuple
from urllib.parse import urlparse
import requests

try:
    import arxiv
    ARXIV_AVAILABLE = True
except ImportError:
    ARXIV_AVAILABLE = False

try:
    from nougat import NougatModel
    from nougat.postprocessing import markdown_compatible
    from nougat.utils.checkpoint import get_checkpoint
    from nougat.utils.device import move_to_device
    NOUGAT_AVAILABLE = True
except ImportError:
    NOUGAT_AVAILABLE = False

from models.state import ResearchThread, CandidateMethodModel

logger = logging.getLogger(__name__)


class PDFAnalyzer:
    """PDF文档分析器 - 使用Nougat进行深度分析"""
    
    def __init__(self, nougat_model_tag: str = "0.1.0-small"):
        self.nougat_model_tag = nougat_model_tag
        self.nougat_model = None
        self.temp_dir = Path(tempfile.mkdtemp())
        
        # 初始化Nougat模型
        if NOUGAT_AVAILABLE:
            try:
                self._init_nougat_model()
                self.use_nougat = True
                logger.info("Nougat模型初始化成功")
            except Exception as e:
                logger.warning(f"Nougat模型初始化失败: {e}")
                self.use_nougat = False
        else:
            self.use_nougat = False
            logger.warning("Nougat不可用，将使用基础文本提取")
        
        # 检查arXiv库
        if not ARXIV_AVAILABLE:
            logger.warning("arXiv库不可用，无法直接下载论文")
    
    def _init_nougat_model(self):
        """初始化Nougat模型"""
        try:
            # 获取模型检查点
            checkpoint = get_checkpoint(model_tag=self.nougat_model_tag)
            if checkpoint is None:
                logger.error(f"无法获取Nougat模型检查点: {self.nougat_model_tag}")
                return
            
            # 加载模型
            self.nougat_model = NougatModel.from_pretrained(checkpoint)
            
            # 移动到适当的设备
            self.nougat_model = move_to_device(
                self.nougat_model, 
                bf16=False,  # 使用float32以确保兼容性
                cuda=False   # 如果需要GPU支持，设置为True
            )
            
            self.nougat_model.eval()
            logger.info(f"Nougat模型 {self.nougat_model_tag} 加载成功")
            
        except Exception as e:
            logger.error(f"Nougat模型初始化失败: {e}")
            self.nougat_model = None
            raise
    
    def download_arxiv_pdf(self, arxiv_id: str) -> Optional[Path]:
        """
        从arXiv下载PDF文件
        
        Args:
            arxiv_id: arXiv论文ID (例如: "2308.13418" 或 "http://arxiv.org/abs/2308.13418")
            
        Returns:
            下载的PDF文件路径，失败时返回None
        """
        if not ARXIV_AVAILABLE:
            logger.error("arXiv库不可用")
            return None
        
        try:
            # 提取arXiv ID
            if arxiv_id.startswith("http"):
                # 从URL提取ID
                arxiv_id = arxiv_id.split("/")[-1]
                if arxiv_id.startswith("abs/"):
                    arxiv_id = arxiv_id[4:]
            
            logger.info(f"正在下载arXiv论文: {arxiv_id}")
            
            # 搜索论文
            search = arxiv.Search(id_list=[arxiv_id])
            paper = next(search.results())
            
            # 下载PDF
            pdf_path = self.temp_dir / f"{arxiv_id}.pdf"
            paper.download_pdf(dirpath=self.temp_dir, filename=f"{arxiv_id}.pdf")
            
            if pdf_path.exists():
                logger.info(f"PDF下载成功: {pdf_path}")
                return pdf_path
            else:
                logger.error(f"PDF下载失败: {arxiv_id}")
                return None
                
        except Exception as e:
            logger.error(f"arXiv下载失败: {e}")
            return None
    
    def download_pdf_from_url(self, url: str) -> Optional[Path]:
        """
        从URL下载PDF文件
        
        Args:
            url: PDF文件的URL
            
        Returns:
            下载的PDF文件路径，失败时返回None
        """
        try:
            logger.info(f"正在下载PDF: {url}")
            
            # 发送请求
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            # 确定文件名
            parsed_url = urlparse(url)
            filename = Path(parsed_url.path).name
            if not filename.endswith('.pdf'):
                filename = f"document_{hash(url) % 10000}.pdf"
            
            pdf_path = self.temp_dir / filename
            
            # 保存文件
            with open(pdf_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"PDF下载成功: {pdf_path}")
            return pdf_path
            
        except Exception as e:
            logger.error(f"PDF下载失败: {e}")
            return None
    
    def analyze_pdf_with_nougat(self, pdf_path: Path) -> Optional[Dict]:
        """
        使用Nougat分析PDF文档
        
        Args:
            pdf_path: PDF文件路径
            
        Returns:
            分析结果字典，包含结构化内容
        """
        if not self.use_nougat or self.nougat_model is None:
            logger.warning("Nougat不可用，无法进行深度分析")
            return None
        
        try:
            logger.info(f"正在使用Nougat分析PDF: {pdf_path}")
            
            # 使用命令行工具进行分析（更稳定）
            output_dir = self.temp_dir / "nougat_output"
            output_dir.mkdir(exist_ok=True)
            
            # 构建nougat命令
            cmd = [
                "nougat", 
                str(pdf_path),
                "-o", str(output_dir),
                "-m", self.nougat_model_tag,
                "--no-skipping"  # 避免页面跳过
            ]
            
            # 执行命令
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                timeout=300  # 5分钟超时
            )
            
            if result.returncode != 0:
                logger.error(f"Nougat分析失败: {result.stderr}")
                return None
            
            # 查找输出文件
            mmd_files = list(output_dir.glob("*.mmd"))
            if not mmd_files:
                logger.error("未找到Nougat输出文件")
                return None
            
            # 读取输出内容
            mmd_content = mmd_files[0].read_text(encoding='utf-8')
            
            # 解析内容
            analysis_result = self._parse_nougat_output(mmd_content)
            analysis_result["raw_markdown"] = mmd_content
            analysis_result["source_file"] = str(pdf_path)
            
            logger.info("Nougat分析完成")
            return analysis_result
            
        except subprocess.TimeoutExpired:
            logger.error("Nougat分析超时")
            return None
        except Exception as e:
            logger.error(f"Nougat分析失败: {e}")
            return None
    
    def _parse_nougat_output(self, markdown_content: str) -> Dict:
        """
        解析Nougat输出的Markdown内容
        
        Args:
            markdown_content: Nougat输出的Markdown文本
            
        Returns:
            结构化的分析结果
        """
        analysis = {
            "title": "",
            "abstract": "",
            "authors": [],
            "sections": [],
            "equations": [],
            "tables": [],
            "figures": [],
            "references": [],
            "key_concepts": [],
            "methodologies": [],
            "findings": []
        }
        
        try:
            lines = markdown_content.split('\n')
            current_section = None
            current_content = []
            
            for line in lines:
                line = line.strip()
                
                # 提取标题
                if line.startswith('# ') and not analysis["title"]:
                    analysis["title"] = line[2:].strip()
                
                # 提取章节
                elif line.startswith('#'):
                    # 保存之前的章节
                    if current_section:
                        analysis["sections"].append({
                            "title": current_section,
                            "content": '\n'.join(current_content).strip()
                        })
                    
                    current_section = line.lstrip('#').strip()
                    current_content = []
                
                # 提取摘要
                elif "abstract" in line.lower() and not analysis["abstract"]:
                    # 下一行通常是摘要内容
                    continue
                elif current_section and "abstract" in current_section.lower():
                    current_content.append(line)
                    if len('\n'.join(current_content)) > 50:  # 假设摘要已完整
                        analysis["abstract"] = '\n'.join(current_content).strip()
                
                # 提取方程式
                elif line.startswith('$$') or '$$' in line:
                    equation = re.findall(r'\$\$(.*?)\$\$', line)
                    if equation:
                        analysis["equations"].extend(equation)
                
                # 提取表格
                elif '|' in line and '-' in line:
                    # 简单的表格检测
                    if line not in analysis["tables"]:
                        analysis["tables"].append(line)
                
                # 提取图片引用
                elif line.startswith('![') or '[FIGURE' in line:
                    analysis["figures"].append(line)
                
                # 收集当前章节内容
                elif current_section:
                    current_content.append(line)
            
            # 保存最后一个章节
            if current_section:
                analysis["sections"].append({
                    "title": current_section,
                    "content": '\n'.join(current_content).strip()
                })
            
            # 提取关键概念和方法论
            full_text = markdown_content.lower()
            analysis["key_concepts"] = self._extract_key_concepts(full_text)
            analysis["methodologies"] = self._extract_methodologies(full_text)
            analysis["findings"] = self._extract_findings(analysis["sections"])
            
        except Exception as e:
            logger.warning(f"解析Nougat输出时出错: {e}")
        
        return analysis
    
    def _extract_key_concepts(self, text: str) -> List[str]:
        """从文本中提取关键概念"""
        # 常见的技术关键词模式
        concept_patterns = [
            r'\\b(neural network|deep learning|machine learning|artificial intelligence)\\b',
            r'\\b(algorithm|model|method|approach|technique)\\b',
            r'\\b(optimization|training|learning|inference)\\b',
            r'\\b(transformer|attention|convolution|lstm|gru)\\b',
            r'\\b(classification|regression|clustering|detection)\\b'
        ]
        
        concepts = set()
        for pattern in concept_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            concepts.update(matches)
        
        return list(concepts)[:10]  # 返回前10个概念
    
    def _extract_methodologies(self, text: str) -> List[str]:
        """从文本中提取方法论"""
        # 方法论相关的模式
        method_patterns = [
            r'we propose (.*?)\\.',
            r'our method (.*?)\\.',
            r'we introduce (.*?)\\.',
            r'the algorithm (.*?)\\.',
            r'our approach (.*?)\\.'
        ]
        
        methodologies = []
        for pattern in method_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            methodologies.extend([m.strip() for m in matches])
        
        return methodologies[:5]  # 返回前5个方法论
    
    def _extract_findings(self, sections: List[Dict]) -> List[str]:
        """从章节中提取主要发现"""
        findings = []
        
        # 查找结论、结果等章节
        result_sections = [
            s for s in sections 
            if any(keyword in s["title"].lower() 
                  for keyword in ["conclusion", "result", "finding", "discussion"])
        ]
        
        for section in result_sections:
            content = section["content"]
            # 提取以特定词语开头的句子
            sentences = re.split(r'[.!?]+', content)
            for sentence in sentences:
                sentence = sentence.strip()
                if any(starter in sentence.lower() 
                      for starter in ["we found", "results show", "our findings", "we demonstrate"]):
                    findings.append(sentence)
        
        return findings[:3]  # 返回前3个发现
    
    def enhance_research_thread_with_pdf(self, thread: ResearchThread, 
                                       arxiv_id: Optional[str] = None) -> ResearchThread:
        """
        使用PDF分析增强研究线索
        
        Args:
            thread: 原始研究线索
            arxiv_id: 可选的arXiv ID
            
        Returns:
            增强后的研究线索
        """
        try:
            pdf_path = None
            
            # 尝试下载PDF
            if arxiv_id:
                pdf_path = self.download_arxiv_pdf(arxiv_id)
            elif thread.get("url"):
                # 如果URL是arXiv链接
                if "arxiv.org" in thread["url"]:
                    arxiv_id = thread["url"].split("/")[-1]
                    pdf_path = self.download_arxiv_pdf(arxiv_id)
                # 如果是直接的PDF链接
                elif thread["url"].endswith(".pdf"):
                    pdf_path = self.download_pdf_from_url(thread["url"])
            
            if not pdf_path:
                logger.warning(f"无法下载PDF: {thread['title']}")
                return thread
            
            # 使用Nougat分析PDF
            analysis = self.analyze_pdf_with_nougat(pdf_path)
            if not analysis:
                logger.warning(f"PDF分析失败: {thread['title']}")
                return thread
            
            # 增强研究线索
            enhanced_thread = thread.copy()
            
            # 更新描述（如果有摘要）
            if analysis["abstract"]:
                enhanced_thread["description"] = analysis["abstract"]
            
            # 增强关键词
            original_keywords = set(enhanced_thread.get("keywords", []))
            new_keywords = set(analysis["key_concepts"])
            enhanced_thread["keywords"] = list(original_keywords.union(new_keywords))
            
            # 添加分析结果作为元数据
            enhanced_thread["pdf_analysis"] = {
                "methodologies": analysis["methodologies"],
                "key_findings": analysis["findings"],
                "section_count": len(analysis["sections"]),
                "equation_count": len(analysis["equations"]),
                "table_count": len(analysis["tables"]),
                "figure_count": len(analysis["figures"])
            }
            
            logger.info(f"研究线索增强完成: {thread['title']}")
            return enhanced_thread
            
        except Exception as e:
            logger.error(f"研究线索增强失败: {e}")
            return thread
    
    def extract_methods_from_pdf_analysis(self, analysis: Dict, domain: str) -> List[CandidateMethodModel]:
        """
        从PDF分析结果中提取候选方法和模型
        
        Args:
            analysis: PDF分析结果
            domain: 研究领域
            
        Returns:
            候选方法/模型列表
        """
        methods = []
        
        try:
            # 从方法论中提取
            for i, methodology in enumerate(analysis.get("methodologies", [])):
                method = CandidateMethodModel(
                    name=f"Method_{i+1}",
                    description=methodology,
                    domain=domain,
                    strengths=["Novel approach", "Empirically validated"],
                    weaknesses=["Requires validation", "Domain specific"],
                    paper_title=analysis.get("title", "Unknown"),
                    paper_url=analysis.get("source_file", ""),
                    authors=[],
                    publication_year=None,
                    citation_count=None,
                    relevance_score=0.8
                )
                methods.append(method)
            
            # 从关键概念中提取
            key_concepts = analysis.get("key_concepts", [])
            if key_concepts:
                concept_method = CandidateMethodModel(
                    name="Concept_Integration",
                    description=f"Integration of key concepts: {', '.join(key_concepts)}",
                    domain=domain,
                    strengths=["Multi-concept integration", "Comprehensive approach"],
                    weaknesses=["Complex implementation", "Requires expertise"],
                    paper_title=analysis.get("title", "Unknown"),
                    paper_url=analysis.get("source_file", ""),
                    authors=[],
                    publication_year=None,
                    citation_count=None,
                    relevance_score=0.7
                )
                methods.append(concept_method)
        
        except Exception as e:
            logger.error(f"从PDF分析中提取方法失败: {e}")
        
        return methods
    
    def cleanup(self):
        """清理临时文件"""
        try:
            import shutil
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                logger.info("临时文件清理完成")
        except Exception as e:
            logger.warning(f"临时文件清理失败: {e}")
    
    def __del__(self):
        """析构函数，自动清理资源"""
        self.cleanup()


class EnhancedPDFMethodExtractor:
    """增强的PDF方法提取器，结合Nougat分析"""
    
    def __init__(self):
        self.pdf_analyzer = PDFAnalyzer()
    
    def extract_methods_from_arxiv_papers(self, arxiv_ids: List[str], 
                                        domain: str) -> List[CandidateMethodModel]:
        """
        从arXiv论文中提取方法
        
        Args:
            arxiv_ids: arXiv论文ID列表
            domain: 研究领域
            
        Returns:
            候选方法列表
        """
        all_methods = []
        
        for arxiv_id in arxiv_ids:
            try:
                # 下载并分析PDF
                pdf_path = self.pdf_analyzer.download_arxiv_pdf(arxiv_id)
                if not pdf_path:
                    continue
                
                analysis = self.pdf_analyzer.analyze_pdf_with_nougat(pdf_path)
                if not analysis:
                    continue
                
                # 提取方法
                methods = self.pdf_analyzer.extract_methods_from_pdf_analysis(analysis, domain)
                all_methods.extend(methods)
                
            except Exception as e:
                logger.error(f"处理arXiv论文 {arxiv_id} 失败: {e}")
                continue
        
        return all_methods
