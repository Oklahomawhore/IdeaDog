import logging
from typing import List
from models.state import SystemState, ResearchThread
from agents.domain_searcher import DomainSearcherAgent
from langchain_core.tools import tool


logger = logging.getLogger(__name__)


class InterdisciplinarySearcherAgent:
    """跨学科搜索代理 - 搜索相关跨学科领域的研究线索"""
    
    def __init__(self):
        self.domain_searcher = DomainSearcherAgent()
        
        # 跨学科研究热点
        self.interdisciplinary_topics = {
            ("计算机科学", "医学"): [
                "医疗AI诊断系统",
                "生物医学数据挖掘",
                "智能手术机器人",
                "个性化治疗算法",
                "医疗图像识别"
            ],
            ("计算机科学", "生物学"): [
                "生物信息学算法",
                "基因序列分析",
                "蛋白质折叠预测",
                "进化计算",
                "生物网络建模"
            ],
            ("医学", "生物学"): [
                "分子医学研究",
                "基因治疗技术",
                "生物标志物应用",
                "细胞治疗方法",
                "药物基因组学"
            ],
            ("物理学", "计算机科学"): [
                "量子计算算法",
                "物理模拟软件",
                "计算物理方法",
                "量子机器学习",
                "光子计算技术"
            ],
            ("数学", "计算机科学"): [
                "算法复杂度理论",
                "机器学习数学基础",
                "计算几何应用",
                "图论算法",
                "概率计算模型"
            ]
        }
    
    def search_interdisciplinary_threads(self, state: SystemState) -> SystemState:
        """
        搜索跨学科研究线索
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info(f"开始搜索跨学科线索，相关领域: {state['related_domains']}")
        
        primary_domain = state["primary_domain"]
        related_domains = state["related_domains"]
        research_interest = state["research_interest"]
        
        interdisciplinary_threads = []
        
        # 搜索每个相关领域的线索
        for related_domain in related_domains:
            # 搜索单个领域的线索
            domain_threads = self.domain_searcher._search_domain_with_arxiv(
                related_domain, research_interest
            )
            interdisciplinary_threads.extend(domain_threads)
            
            # 搜索跨学科组合的线索
            cross_domain_threads = self._search_cross_domain_threads(
                primary_domain, related_domain, research_interest
            )
            interdisciplinary_threads.extend(cross_domain_threads)
        
        # 按相关性排序并去重
        interdisciplinary_threads = self._deduplicate_threads(interdisciplinary_threads)
        interdisciplinary_threads.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "interdisciplinary_threads": interdisciplinary_threads[:10],  # 保留前10个
            "current_step": "interdisciplinary_searched",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"找到{len(interdisciplinary_threads)}个跨学科研究线索"}
            ]
        })
        
        logger.info(f"跨学科搜索完成，找到{len(interdisciplinary_threads)}个线索")
        return updated_state
    
    def _search_cross_domain_threads(self, domain_a: str, domain_b: str, research_interest: str) -> List[ResearchThread]:
        """搜索两个领域交叉的研究线索"""
        threads = []
        
        # 尝试正向和反向的领域组合
        domain_pairs = [
            (domain_a, domain_b),
            (domain_b, domain_a)
        ]
        
        for pair in domain_pairs:
            topics = self.interdisciplinary_topics.get(pair, [])
            
            for i, topic in enumerate(topics):
                relevance_score = self._calculate_cross_domain_relevance(
                    topic, research_interest, domain_a, domain_b
                )
                
                thread = ResearchThread(
                    title=topic,
                    description=f"结合{domain_a}和{domain_b}的{topic}研究",
                    domain=f"{domain_a} × {domain_b}",
                    keywords=topic.split() + [domain_a, domain_b],
                    source="interdisciplinary_database",
                    url=f"https://example.com/interdisciplinary/{hash(topic) % 1000}",
                    relevance_score=relevance_score
                )
                threads.append(thread)
        
        return threads
    
    def _calculate_cross_domain_relevance(self, topic: str, research_interest: str, 
                                        domain_a: str, domain_b: str) -> float:
        """计算跨学科主题的相关性"""
        # 基础相关性计算
        topic_words = set(topic.lower().split())
        interest_words = set(research_interest.lower().split())
        domain_words = set([domain_a.lower(), domain_b.lower()])
        
        # 词汇重叠
        topic_overlap = len(topic_words.intersection(interest_words))
        domain_overlap = len(domain_words.intersection(interest_words))
        
        # 计算综合相关性
        base_score = (topic_overlap * 0.7 + domain_overlap * 0.3) / max(len(topic_words), 1)
        
        # 跨学科研究通常有额外的创新价值，给予bonus
        interdisciplinary_bonus = 0.2
        
        # 添加一些变化
        import random
        random.seed(hash(topic + domain_a + domain_b) % 1000)
        variation = random.uniform(-0.1, 0.1)
        
        final_score = min(base_score + interdisciplinary_bonus + variation, 1.0)
        return max(final_score, 0.1)  # 确保最小值
    
    def _deduplicate_threads(self, threads: List[ResearchThread]) -> List[ResearchThread]:
        """去除重复的研究线索"""
        seen_titles = set()
        unique_threads = []
        
        for thread in threads:
            if thread["title"] not in seen_titles:
                seen_titles.add(thread["title"])
                unique_threads.append(thread)
        
        return unique_threads
    
    def find_emerging_intersections(self, domain_a: str, domain_b: str) -> List[str]:
        """找到两个领域的新兴交叉点"""
        emerging_topics = []
        
        # 预定义的新兴交叉领域
        emerging_intersections = {
            ("计算机科学", "心理学"): ["计算心理学", "情感计算", "认知AI"],
            ("医学", "材料科学"): ["生物材料", "医疗器械材料", "药物载体"],
            ("环境科学", "计算机科学"): ["环境监测AI", "气候模型计算", "生态系统建模"],
            ("经济学", "计算机科学"): ["算法交易", "金融科技", "经济建模仿真"],
            ("社会学", "计算机科学"): ["社交网络分析", "数字社会学", "计算社会科学"]
        }
        
        # 查找匹配的交叉领域
        for key, topics in emerging_intersections.items():
            if (domain_a in key and domain_b in key) or (domain_b in key and domain_a in key):
                emerging_topics.extend(topics)
                break
        
        return emerging_topics
