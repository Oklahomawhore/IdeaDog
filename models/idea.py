from dataclasses import dataclass
from typing import List, Optional


@dataclass
class ResearchIdea:
    """表示一个研究创意"""
    title: str
    description: str
    combined_fields: List[str]
    methodology: str
    expected_outcomes: str
    feasibility_score: float
    novelty_score: float
    impact_potential: float
    
    def __str__(self) -> str:
        return f"""
创意标题: {self.title}
描述: {self.description}
结合领域: {', '.join(self.combined_fields)}
研究方法: {self.methodology}
预期成果: {self.expected_outcomes}
可行性评分: {self.feasibility_score:.2f}/10
新颖性评分: {self.novelty_score:.2f}/10
影响潜力: {self.impact_potential:.2f}/10
"""


@dataclass 
class ResearchPaper:
    """表示一篇研究论文"""
    title: str
    authors: List[str]
    abstract: str
    keywords: List[str]
    url: Optional[str] = None
    published_date: Optional[str] = None
    source: str = "unknown"
    
    def __str__(self) -> str:
        return f"{self.title} - {', '.join(self.authors[:3])}{'...' if len(self.authors) > 3 else ''}"
