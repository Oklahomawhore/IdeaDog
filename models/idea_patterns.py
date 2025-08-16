"""
学术创意模式定义
定义了四种不同类型的创意生成模式
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional, Dict, Any


class IdeaPatternType(Enum):
    """创意模式类型"""
    METHOD_COMBINATION = "method_combination"        # 方法组合: 结合方法A和方法B
    PROBLEM_REFRAMING = "problem_reframing"          # 问题重构: 重新定义问题并解决被忽视的挑战
    GAP_FILLING = "gap_filling"                      # 空白填补: 识别并填补研究空白
    NEW_BENCHMARK = "new_benchmark"                  # 新基准: 提出新的评估基准或设置


@dataclass
class MethodOrModel:
    """表示一个方法或模型"""
    name: str
    description: str
    domain: str
    strengths: List[str]
    weaknesses: List[str]
    paper_title: str
    paper_url: Optional[str] = None
    authors: List[str] = None
    publication_year: Optional[int] = None
    citation_count: Optional[int] = None
    
    def __post_init__(self):
        if self.authors is None:
            self.authors = []


@dataclass
class MethodCombinationIdea:
    """方法组合创意模式"""
    pattern_type: IdeaPatternType = IdeaPatternType.METHOD_COMBINATION
    method_a: MethodOrModel = None
    method_b: MethodOrModel = None
    combination_rationale: str = ""
    complementary_strengths: Dict[str, str] = None  # {aspect: how_methods_complement}
    integration_strategy: str = ""
    expected_synergy: str = ""
    validation_approach: str = ""
    
    def __post_init__(self):
        if self.complementary_strengths is None:
            self.complementary_strengths = {}


@dataclass
class ProblemReframingIdea:
    """问题重构创意模式"""
    pattern_type: IdeaPatternType = IdeaPatternType.PROBLEM_REFRAMING
    original_problem: str = ""
    existing_solution: MethodOrModel = None
    identified_misassumption: str = ""
    critical_flaw: str = ""
    reframed_problem: str = ""
    new_challenges_addressed: List[str] = None
    proposed_solution_approach: str = ""
    advantages_over_original: str = ""
    
    def __post_init__(self):
        if self.new_challenges_addressed is None:
            self.new_challenges_addressed = []


@dataclass
class GapFillingIdea:
    """空白填补创意模式"""
    pattern_type: IdeaPatternType = IdeaPatternType.GAP_FILLING
    research_area: str = ""
    identified_gap: str = ""
    gap_source: str = ""  # "future_work", "deductive_analysis", "comparative_review"
    current_limitations: List[str] = None
    proposed_solution: str = ""
    methodology: str = ""
    expected_contribution: str = ""
    related_work_analysis: str = ""
    
    def __post_init__(self):
        if self.current_limitations is None:
            self.current_limitations = []


@dataclass
class NewBenchmarkIdea:
    """新基准创意模式"""
    pattern_type: IdeaPatternType = IdeaPatternType.NEW_BENCHMARK
    existing_benchmark: str = ""
    benchmark_area: str = ""
    identified_shortcomings: List[str] = None
    unrealistic_settings: List[str] = None
    proposed_benchmark: str = ""
    improvements_over_existing: str = ""
    evaluation_metrics: List[str] = None
    validation_strategy: str = ""
    
    def __post_init__(self):
        if self.identified_shortcomings is None:
            self.identified_shortcomings = []
        if self.unrealistic_settings is None:
            self.unrealistic_settings = []
        if self.evaluation_metrics is None:
            self.evaluation_metrics = []


@dataclass
class PatternBasedResearchIdea:
    """基于模式的研究创意"""
    title: str
    pattern_type: IdeaPatternType
    pattern_specific_data: Any  # MethodCombinationIdea, ProblemReframingIdea, GapFillingIdea, or NewBenchmarkIdea
    
    # 通用属性
    description: str
    methodology: str
    expected_outcomes: str
    feasibility_score: float
    novelty_score: float
    impact_potential: float
    
    # 候选论文/方法来源
    source_papers: List[MethodOrModel]
    
    # 生成元数据
    generated_timestamp: Optional[str] = None
    search_keywords: List[str] = None
    
    def __post_init__(self):
        if self.source_papers is None:
            self.source_papers = []
        if self.search_keywords is None:
            self.search_keywords = []
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "title": self.title,
            "pattern_type": self.pattern_type.value,
            "description": self.description,
            "methodology": self.methodology,
            "expected_outcomes": self.expected_outcomes,
            "feasibility_score": self.feasibility_score,
            "novelty_score": self.novelty_score,
            "impact_potential": self.impact_potential,
            "source_papers_count": len(self.source_papers),
            "pattern_details": self.pattern_specific_data.__dict__ if hasattr(self.pattern_specific_data, '__dict__') else str(self.pattern_specific_data)
        }
    
    def __str__(self) -> str:
        return f"""
创意标题: {self.title}
创意模式: {self.pattern_type.value}
描述: {self.description}
研究方法: {self.methodology}
预期成果: {self.expected_outcomes}
可行性评分: {self.feasibility_score:.2f}/1.0
新颖性评分: {self.novelty_score:.2f}/1.0
影响潜力: {self.impact_potential:.2f}/1.0
源论文数量: {len(self.source_papers)}
"""


class IdeaPatternMatcher:
    """创意模式匹配器"""
    
    @staticmethod
    def suggest_pattern_for_interest(research_interest: str) -> List[IdeaPatternType]:
        """
        根据研究兴趣建议合适的创意模式
        
        Args:
            research_interest: 用户的研究兴趣描述
            
        Returns:
            推荐的创意模式列表
        """
        interest_lower = research_interest.lower()
        suggested_patterns = []
        
        # 检测是否适合方法组合模式
        method_combination_keywords = [
            "结合", "融合", "混合", "组合", "整合", "协同", "联合", "结构化", "多方法"
        ]
        if any(keyword in interest_lower for keyword in method_combination_keywords):
            suggested_patterns.append(IdeaPatternType.METHOD_COMBINATION)
        
        # 检测是否适合问题重构模式
        problem_reframing_keywords = [
            "重新定义", "重构", "重新思考", "挑战假设", "新角度", "重新审视", "重新建模", "质疑"
        ]
        if any(keyword in interest_lower for keyword in problem_reframing_keywords):
            suggested_patterns.append(IdeaPatternType.PROBLEM_REFRAMING)
        
        # 检测是否适合空白填补模式
        gap_filling_keywords = [
            "空白", "缺失", "未解决", "未探索", "缺乏", "不足", "遗漏", "空缺", "需要研究"
        ]
        if any(keyword in interest_lower for keyword in gap_filling_keywords):
            suggested_patterns.append(IdeaPatternType.GAP_FILLING)
        
        # 检测是否适合新基准模式
        new_benchmark_keywords = [
            "基准", "评估", "测试", "标准", "度量", "比较", "评价", "基准测试", "性能测试"
        ]
        if any(keyword in interest_lower for keyword in new_benchmark_keywords):
            suggested_patterns.append(IdeaPatternType.NEW_BENCHMARK)
        
        # 如果没有明确匹配，返回所有模式
        if not suggested_patterns:
            suggested_patterns = list(IdeaPatternType)
        
        return suggested_patterns
