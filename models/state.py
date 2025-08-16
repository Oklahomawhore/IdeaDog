from typing import List, Dict, Optional, TypedDict, Any
from models.idea_patterns import IdeaPatternType, MethodOrModel


def add_messages(existing, new):
    """简单的消息合并函数"""
    if existing is None:
        existing = []
    if isinstance(new, list):
        return existing + new
    return existing + [new]


class ResearchThread(TypedDict):
    """表示一个研究线索"""
    title: str
    description: str
    domain: str
    keywords: List[str]
    source: str  # arxiv, scholar, web
    url: Optional[str]
    relevance_score: float


class IdeaCombination(TypedDict):
    """表示一个A+B类型的创意组合"""
    title: str
    description: str
    field_a: str
    field_b: str
    combination_rationale: str
    novelty_score: float
    feasibility_score: float
    impact_potential: float
    pattern_type: Optional[str]  # 创意模式类型


class CandidateMethodModel(TypedDict):
    """表示从arXiv或Google Scholar搜索到的候选方法/模型"""
    name: str
    description: str
    domain: str
    strengths: List[str]
    weaknesses: List[str]
    paper_title: str
    paper_url: Optional[str]
    authors: List[str]
    publication_year: Optional[int]
    citation_count: Optional[int]
    relevance_score: float


class SystemState(TypedDict):
    """系统的全局状态"""
    # 用户输入的研究兴趣
    research_interest: str
    
    # 解析出的主要研究领域和相关领域
    primary_domain: str
    related_domains: List[str]
    
    # 推荐的创意模式
    suggested_patterns: List[str]  # IdeaPatternType values
    
    # 搜索到的研究线索
    primary_threads: List[ResearchThread]
    interdisciplinary_threads: List[ResearchThread]
    
    # 从文献中提取的候选方法/模型
    candidate_methods: List[CandidateMethodModel]
    
    # 生成的创意组合（按模式分组）
    idea_combinations: List[IdeaCombination]
    
    # 最终评估结果
    final_ideas: List[IdeaCombination]
    
    # 消息历史（用于LangGraph的消息传递）
    messages: List[Any]
    
    # 处理状态和错误信息
    current_step: str
    error_message: Optional[str]
