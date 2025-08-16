"""
方法/模型提取器 - 从搜索结果中提取候选方法和模型
支持从arXiv和Google Scholar搜索结果中识别和提取研究方法，集成PDF深度分析
"""

import logging
import re
from typing import List, Dict, Optional
from models.state import CandidateMethodModel, ResearchThread

try:
    from .pdf_analyzer import EnhancedPDFMethodExtractor
    PDF_EXTRACTOR_AVAILABLE = True
except ImportError:
    PDF_EXTRACTOR_AVAILABLE = False

logger = logging.getLogger(__name__)


class MethodModelExtractor:
    """从研究线索中提取候选方法和模型，支持PDF深度分析"""
    
    def __init__(self, enable_pdf_analysis: bool = True):
        # 初始化PDF方法提取器
        self.enable_pdf_analysis = enable_pdf_analysis and PDF_EXTRACTOR_AVAILABLE
        if self.enable_pdf_analysis:
            try:
                self.pdf_extractor = EnhancedPDFMethodExtractor()
                logger.info("PDF方法提取器初始化成功")
            except Exception as e:
                logger.warning(f"PDF方法提取器初始化失败: {e}")
                self.enable_pdf_analysis = False
                self.pdf_extractor = None
        else:
            self.pdf_extractor = None
            if enable_pdf_analysis:
                logger.warning("PDF方法提取器不可用")
        
        # 常见方法/模型指示词
        self.method_indicators = [
            "algorithm", "method", "approach", "technique", "framework",
            "model", "network", "architecture", "system", "strategy",
            "算法", "方法", "技术", "框架", "模型", "网络", "架构", "系统", "策略"
        ]
        
        # 领域特定的强项关键词
        self.strength_keywords = {
            "accuracy": ["精确", "准确", "precise", "accurate"],
            "efficiency": ["高效", "快速", "efficient", "fast", "rapid"],
            "robustness": ["鲁棒", "稳定", "robust", "stable", "reliable"],
            "scalability": ["可扩展", "扩展性", "scalable", "scale"],
            "interpretability": ["可解释", "解释性", "interpretable", "explainable"],
            "generalization": ["泛化", "通用", "general", "universal"],
            "real-time": ["实时", "real-time", "online"],
            "low-resource": ["低资源", "轻量", "lightweight", "efficient"]
        }
        
        # 弱点关键词
        self.weakness_keywords = {
            "computational_cost": ["计算复杂", "computational", "expensive", "slow"],
            "data_requirement": ["数据需求", "大量数据", "data-hungry", "data requirement"],
            "overfitting": ["过拟合", "overfitting", "overfit"],
            "interpretability": ["黑盒", "不可解释", "black-box", "opaque"],
            "generalization": ["泛化差", "特定", "domain-specific", "limited"],
            "stability": ["不稳定", "unstable", "sensitive"],
            "scalability": ["扩展性差", "not scalable", "limited scale"]
        }
    
    def extract_methods_from_threads(self, threads: List[ResearchThread]) -> List[CandidateMethodModel]:
        """
        从研究线索中提取候选方法和模型，支持PDF深度分析
        
        Args:
            threads: 研究线索列表
            
        Returns:
            候选方法/模型列表
        """
        logger.info(f"开始从{len(threads)}个研究线索中提取方法/模型")
        
        candidate_methods = []
        arxiv_ids_for_pdf_analysis = []
        
        # 首先进行基础提取
        for thread in threads:
            method = self._extract_method_from_thread(thread)
            if method:
                candidate_methods.append(method)
                
                # 收集arXiv ID进行PDF分析
                if self.enable_pdf_analysis and thread.get("source") == "arxiv":
                    arxiv_id = self._extract_arxiv_id_from_url(thread.get("url", ""))
                    if arxiv_id:
                        arxiv_ids_for_pdf_analysis.append(arxiv_id)
        
        # 如果启用PDF分析，进行深度方法提取
        if self.enable_pdf_analysis and self.pdf_extractor and arxiv_ids_for_pdf_analysis:
            logger.info(f"开始对{len(arxiv_ids_for_pdf_analysis)}个arXiv论文进行PDF深度分析")
            try:
                # 确定主要领域
                primary_domain = self._determine_primary_domain(threads)
                
                # 从PDF中提取方法
                pdf_methods = self.pdf_extractor.extract_methods_from_arxiv_papers(
                    arxiv_ids_for_pdf_analysis, primary_domain
                )
                
                logger.info(f"从PDF分析中提取到{len(pdf_methods)}个方法")
                candidate_methods.extend(pdf_methods)
                
            except Exception as e:
                logger.warning(f"PDF方法提取失败: {e}")
        
        # 去重和排序
        candidate_methods = self._deduplicate_methods(candidate_methods)
        candidate_methods.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        logger.info(f"提取到{len(candidate_methods)}个候选方法/模型")
        return candidate_methods
    
    def _determine_primary_domain(self, threads: List[ResearchThread]) -> str:
        """确定研究线索的主要领域"""
        if not threads:
            return "计算机科学"
        
        # 统计领域出现频率
        domain_counts = {}
        for thread in threads:
            domain = thread.get("domain", "计算机科学")
            domain_counts[domain] = domain_counts.get(domain, 0) + 1
        
        # 返回最常见的领域
        return max(domain_counts.items(), key=lambda x: x[1])[0]
    
    def _extract_arxiv_id_from_url(self, url: str) -> Optional[str]:
        """从arXiv URL中提取论文ID"""
        try:
            if not url:
                return None
            
            # 处理不同格式的arXiv URL
            if "arxiv.org" in url:
                # 例如: http://arxiv.org/abs/2308.13418
                if "/abs/" in url:
                    return url.split("/abs/")[-1]
                elif "/pdf/" in url:
                    return url.split("/pdf/")[-1].replace(".pdf", "")
            
            # 如果已经是ID格式
            if url and not url.startswith("http"):
                return url
            
            return None
        except Exception as e:
            logger.warning(f"提取arXiv ID失败: {e}")
            return None
    
    def _extract_method_from_thread(self, thread: ResearchThread) -> Optional[CandidateMethodModel]:
        """从单个研究线索中提取方法/模型信息"""
        title = thread["title"]
        description = thread["description"]
        domain = thread["domain"]
        
        # 检查是否包含方法/模型指示词
        combined_text = (title + " " + description).lower()
        has_method_indicator = any(indicator in combined_text for indicator in self.method_indicators)
        
        if not has_method_indicator:
            return None
        
        # 提取方法名称
        method_name = self._extract_method_name(title, description)
        if not method_name:
            method_name = title  # 使用标题作为fallback
        
        # 分析强项和弱点
        strengths = self._analyze_strengths(combined_text)
        weaknesses = self._analyze_weaknesses(combined_text)
        
        # 提取作者信息（如果可用）
        authors = self._extract_authors(description)
        
        # 提取发表年份
        publication_year = self._extract_publication_year(description)
        
        # 估算相关性评分
        relevance_score = thread["relevance_score"]
        
        method = CandidateMethodModel(
            name=method_name,
            description=description,
            domain=domain,
            strengths=strengths,
            weaknesses=weaknesses,
            paper_title=title,
            paper_url=thread.get("url"),
            authors=authors,
            publication_year=publication_year,
            citation_count=None,  # 暂时无法获取
            relevance_score=relevance_score
        )
        
        return method
    
    def _extract_method_name(self, title: str, description: str) -> str:
        """提取方法名称"""
        # 尝试从标题中提取方法名称
        title_lower = title.lower()
        
        # 常见的方法命名模式
        patterns = [
            r'([A-Z][A-Za-z]*[A-Z][A-Za-z]*)',  # CamelCase
            r'([A-Z]+(?:-[A-Z]+)*)',  # 缩写词，如CNN-LSTM
            r'(\w+(?:\s+\w+)*(?:网络|算法|方法|模型))',  # 中文方法名
            r'(\w+(?:\s+\w+)*(?:network|algorithm|method|model))',  # 英文方法名
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, title)
            if matches:
                # 选择最长的匹配作为方法名
                method_name = max(matches, key=len)
                if len(method_name) > 2:  # 过滤太短的匹配
                    return method_name
        
        # 如果没找到，使用标题的前几个词
        words = title.split()
        if len(words) >= 3:
            return " ".join(words[:3])
        
        return title
    
    def _analyze_strengths(self, text: str) -> List[str]:
        """分析方法的强项"""
        strengths = []
        text_lower = text.lower()
        
        for strength_type, keywords in self.strength_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                strength_descriptions = {
                    "accuracy": "高精确度",
                    "efficiency": "计算效率高",
                    "robustness": "鲁棒性强",
                    "scalability": "良好的扩展性",
                    "interpretability": "可解释性好",
                    "generalization": "泛化能力强",
                    "real-time": "支持实时处理",
                    "low-resource": "资源需求低"
                }
                strengths.append(strength_descriptions.get(strength_type, strength_type))
        
        # 如果没有识别出特定强项，添加通用强项
        if not strengths:
            if "improve" in text_lower or "better" in text_lower or "enhance" in text_lower:
                strengths.append("性能改进")
            if "novel" in text_lower or "new" in text_lower or "创新" in text_lower:
                strengths.append("方法创新")
        
        return strengths[:3]  # 最多返回3个强项
    
    def _analyze_weaknesses(self, text: str) -> List[str]:
        """分析方法的潜在弱点"""
        weaknesses = []
        text_lower = text.lower()
        
        for weakness_type, keywords in self.weakness_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                weakness_descriptions = {
                    "computational_cost": "计算复杂度高",
                    "data_requirement": "数据需求大",
                    "overfitting": "容易过拟合",
                    "interpretability": "可解释性差",
                    "generalization": "泛化能力有限",
                    "stability": "稳定性待改进",
                    "scalability": "扩展性受限"
                }
                weaknesses.append(weakness_descriptions.get(weakness_type, weakness_type))
        
        # 基于领域推断常见弱点
        domain_weaknesses = {
            "deep learning": ["计算资源需求高", "黑盒特性"],
            "machine learning": ["数据依赖性强", "参数调优复杂"],
            "computer vision": ["光照敏感", "计算复杂度高"],
            "natural language processing": ["语言特定性", "上下文理解局限"],
            "计算机科学": ["实现复杂度", "硬件依赖"]
        }
        
        # 如果没有识别出明确弱点，根据领域添加通用弱点
        if not weaknesses:
            for domain, common_weaknesses in domain_weaknesses.items():
                if domain in text_lower:
                    weaknesses.extend(common_weaknesses[:2])
                    break
        
        # 默认弱点
        if not weaknesses:
            weaknesses = ["需要进一步验证", "适用范围待扩展"]
        
        return weaknesses[:3]  # 最多返回3个弱点
    
    def _extract_authors(self, description: str) -> List[str]:
        """提取作者信息"""
        # 简单的作者提取模式
        author_patterns = [
            r'作者[：:](.+?)(?:\n|$)',
            r'Authors?[：:](.+?)(?:\n|$)',
            r'by (.+?)(?:\n|$)',
            r'et al\.',
        ]
        
        authors = []
        for pattern in author_patterns:
            matches = re.search(pattern, description, re.IGNORECASE)
            if matches:
                author_text = matches.group(1).strip()
                # 简单分割
                authors = [name.strip() for name in re.split(r'[,;和&]', author_text)]
                break
        
        return authors[:5]  # 最多返回5个作者
    
    def _extract_publication_year(self, description: str) -> Optional[int]:
        """提取发表年份"""
        year_pattern = r'(19|20)\d{2}'
        matches = re.findall(year_pattern, description)
        
        if matches:
            # 返回最新的年份
            years = [int(match + year_match) for match, year_match in 
                    [(match, description[description.find(match):description.find(match)+4][-2:]) 
                     for match in matches]]
            return max(years) if years else None
        
        return None
    
    def _deduplicate_methods(self, methods: List[CandidateMethodModel]) -> List[CandidateMethodModel]:
        """去除重复的方法"""
        seen_names = set()
        unique_methods = []
        
        for method in methods:
            # 使用名称的标准化版本作为去重键
            normalized_name = method["name"].lower().strip()
            
            if normalized_name not in seen_names:
                seen_names.add(normalized_name)
                unique_methods.append(method)
        
        return unique_methods
    
    def enhance_methods_with_literature_info(self, methods: List[CandidateMethodModel], 
                                           additional_info: Dict[str, Dict]) -> List[CandidateMethodModel]:
        """
        使用额外的文献信息增强方法信息
        
        Args:
            methods: 原始方法列表
            additional_info: 额外信息字典，键为方法名，值为信息字典
            
        Returns:
            增强后的方法列表
        """
        enhanced_methods = []
        
        for method in methods:
            enhanced_method = method.copy()
            method_name = method["name"]
            
            if method_name in additional_info:
                extra_info = additional_info[method_name]
                
                # 更新引用数量
                if "citation_count" in extra_info:
                    enhanced_method["citation_count"] = extra_info["citation_count"]
                
                # 增强强项和弱点
                if "additional_strengths" in extra_info:
                    current_strengths = set(enhanced_method["strengths"])
                    new_strengths = current_strengths.union(extra_info["additional_strengths"])
                    enhanced_method["strengths"] = list(new_strengths)[:4]
                
                if "additional_weaknesses" in extra_info:
                    current_weaknesses = set(enhanced_method["weaknesses"])
                    new_weaknesses = current_weaknesses.union(extra_info["additional_weaknesses"])
                    enhanced_method["weaknesses"] = list(new_weaknesses)[:4]
                
                # 更新相关性评分
                if "relevance_boost" in extra_info:
                    enhanced_method["relevance_score"] = min(1.0, 
                        enhanced_method["relevance_score"] + extra_info["relevance_boost"])
            
            enhanced_methods.append(enhanced_method)
        
        return enhanced_methods
