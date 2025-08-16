import arxiv
import time
import logging
from typing import List, Optional
from models.idea import ResearchPaper


logger = logging.getLogger(__name__)


class ArxivSearchTool:
    """arXiv搜索工具"""
    
    def __init__(self, max_results: int = 10):
        self.max_results = max_results
        self.client = arxiv.Client()
    
    def search(self, query: str, category: Optional[str] = None) -> List[ResearchPaper]:
        """
        搜索arXiv论文
        
        Args:
            query: 搜索查询
            category: 可选的arXiv分类 (如 cs.AI, cs.LG等)
            
        Returns:
            研究论文列表
        """
        try:
            # 构建搜索查询
            search_query = query
            if category:
                search_query = f"cat:{category} AND ({query})"
            
            # 执行搜索
            search = arxiv.Search(
                query=search_query,
                max_results=self.max_results,
                sort_by=arxiv.SortCriterion.SubmittedDate
            )
            
            papers = []
            for result in self.client.results(search):
                paper = ResearchPaper(
                    title=result.title,
                    authors=[author.name for author in result.authors],
                    abstract=result.summary,
                    keywords=[], # arXiv不直接提供keywords
                    url=result.pdf_url,
                    published_date=result.published.strftime("%Y-%m-%d"),
                    source="arxiv"
                )
                papers.append(paper)
                
                # 添加延迟以避免过于频繁的请求
                time.sleep(0.1)
            
            logger.info(f"从arXiv搜索到 {len(papers)} 篇论文，查询: {query}")
            return papers
            
        except Exception as e:
            logger.error(f"arXiv搜索失败: {e}")
            return []
    
    def search_by_categories(self, query: str, categories: List[str]) -> List[ResearchPaper]:
        """
        在多个类别中搜索
        
        Args:
            query: 搜索查询
            categories: arXiv分类列表
            
        Returns:
            所有类别的研究论文列表
        """
        all_papers = []
        for category in categories:
            papers = self.search(query, category)
            all_papers.extend(papers)
            time.sleep(0.5)  # 类别之间的延迟
        
        # 去重（基于标题）
        seen_titles = set()
        unique_papers = []
        for paper in all_papers:
            if paper.title not in seen_titles:
                seen_titles.add(paper.title)
                unique_papers.append(paper)
        
        return unique_papers
    
    @staticmethod
    def get_relevant_categories(domain: str) -> List[str]:
        """根据研究领域返回相关的arXiv分类"""
        domain_mappings = {
            "机器学习": ["cs.LG", "cs.AI", "stat.ML"],
            "计算机视觉": ["cs.CV", "cs.AI", "eess.IV"],
            "自然语言处理": ["cs.CL", "cs.AI", "cs.LG"],
            "医疗": ["q-bio.QM", "cs.LG", "eess.SP"],
            "生物信息学": ["q-bio.GN", "q-bio.QM", "cs.LG"],
            "物理": ["physics.comp-ph", "cond-mat", "hep-th"],
            "数学": ["math.CO", "math.ST", "math.OC"],
            "经济学": ["econ.EM", "q-fin.ST", "cs.GT"],
            "社会科学": ["cs.CY", "cs.AI", "physics.soc-ph"]
        }
        
        # 默认分类
        default_categories = ["cs.AI", "cs.LG", "cs.CL"]
        
        for key, categories in domain_mappings.items():
            if key in domain.lower():
                return categories
        
        return default_categories
