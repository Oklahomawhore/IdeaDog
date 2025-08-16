import logging
import random
from typing import List
from models.state import SystemState, IdeaCombination


logger = logging.getLogger(__name__)


class IdeaCombinerAgent:
    """创意结合代理 - 将不同领域的研究线索结合生成A+B类型的创新研究创意"""
    
    def __init__(self):
        # 创意结合模板
        self.combination_templates = [
            "将{field_a}中的{method_a}应用到{field_b}的{problem_b}中",
            "结合{field_a}的{theory_a}和{field_b}的{data_b}来解决{common_problem}",
            "使用{field_b}的{approach_b}来改进{field_a}中的{limitation_a}",
            "在{field_a}和{field_b}的交叉点开发新的{innovation_type}",
            "将{field_a}的{tool_a}与{field_b}的{insight_b}结合创造{new_solution}"
        ]
        
        # 研究方法库
        self.research_methods = {
            "计算机科学": ["机器学习算法", "深度神经网络", "优化算法", "数据挖掘技术", "并行计算"],
            "医学": ["临床试验", "病理分析", "影像学检查", "生物标志物检测", "药物筛选"],
            "生物学": ["基因测序", "蛋白质分析", "细胞培养", "分子标记", "进化分析"],
            "物理学": ["数值模拟", "实验测量", "理论建模", "光谱分析", "粒子检测"],
            "数学": ["统计分析", "数值计算", "理论证明", "模型构建", "概率推理"]
        }
    
    def combine_ideas(self, state: SystemState) -> SystemState:
        """
        结合不同领域的研究线索生成创新创意
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info("开始结合创意")
        
        primary_threads = state.get("primary_threads", [])
        interdisciplinary_threads = state.get("interdisciplinary_threads", [])
        primary_domain = state["primary_domain"]
        related_domains = state["related_domains"]
        
        idea_combinations = []
        
        # 生成主要领域内的创意组合
        idea_combinations.extend(
            self._generate_intra_domain_combinations(primary_threads, primary_domain)
        )
        
        # 生成跨领域创意组合
        for related_domain in related_domains:
            combinations = self._generate_cross_domain_combinations(
                primary_threads, interdisciplinary_threads, 
                primary_domain, related_domain
            )
            idea_combinations.extend(combinations)
        
        # 评估和排序创意
        idea_combinations = self._evaluate_combinations(idea_combinations)
        idea_combinations.sort(
            key=lambda x: (x["novelty_score"] + x["feasibility_score"] + x["impact_potential"]) / 3,
            reverse=True
        )
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "idea_combinations": idea_combinations[:8],  # 保留前8个最佳创意
            "current_step": "ideas_combined",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"生成了{len(idea_combinations)}个创意组合"}
            ]
        })
        
        logger.info(f"创意结合完成，生成{len(idea_combinations)}个组合")
        return updated_state
    
    def _generate_intra_domain_combinations(self, threads: List, domain: str) -> List[IdeaCombination]:
        """生成领域内的创意组合"""
        combinations = []
        
        # 在同一领域内结合不同的研究线索
        for i, thread_a in enumerate(threads[:3]):
            for j, thread_b in enumerate(threads[i+1:4], i+1):
                combination = self._create_combination(
                    thread_a, thread_b, domain, domain
                )
                combinations.append(combination)
        
        return combinations
    
    def _generate_cross_domain_combinations(self, primary_threads: List, 
                                          interdisciplinary_threads: List,
                                          domain_a: str, domain_b: str) -> List[IdeaCombination]:
        """生成跨领域创意组合"""
        combinations = []
        
        # 主要领域与跨学科线索的结合
        interdisciplinary_b = [t for t in interdisciplinary_threads if domain_b in t.get("domain", "")]
        
        for thread_a in primary_threads[:3]:
            for thread_b in interdisciplinary_b[:2]:
                combination = self._create_combination(
                    thread_a, thread_b, domain_a, domain_b
                )
                combinations.append(combination)
        
        return combinations
    
    def _create_combination(self, thread_a, thread_b, field_a: str, field_b: str) -> IdeaCombination:
        """创建单个创意组合"""
        # 生成创意标题
        title = f"{thread_a['title']}与{thread_b['title']}的创新融合"
        
        # 选择组合模板
        template = random.choice(self.combination_templates)
        
        # 获取研究方法
        methods_a = self.research_methods.get(field_a, ["专业方法"])
        methods_b = self.research_methods.get(field_b, ["专业方法"])
        
        # 生成描述
        description = template.format(
            field_a=field_a,
            field_b=field_b,
            method_a=random.choice(methods_a),
            method_b=random.choice(methods_b),
            problem_b=thread_b["title"],
            theory_a=thread_a["title"],
            data_b=f"{field_b}数据",
            common_problem="复杂系统问题",
            approach_b=random.choice(methods_b),
            limitation_a=f"{field_a}中的局限性",
            innovation_type="技术解决方案",
            tool_a=random.choice(methods_a),
            insight_b=thread_b["title"],
            new_solution="创新解决方案"
        )
        
        # 生成结合理由
        combination_rationale = (
            f"通过结合{field_a}的{thread_a['title']}和{field_b}的{thread_b['title']}，"
            f"可以创造出新的研究范式，解决传统单一学科方法无法有效处理的复杂问题。"
        )
        
        combination = IdeaCombination(
            title=title,
            description=description,
            field_a=field_a,
            field_b=field_b,
            combination_rationale=combination_rationale,
            novelty_score=0.0,  # 将在评估阶段计算
            feasibility_score=0.0,
            impact_potential=0.0
        )
        
        return combination
    
    def _evaluate_combinations(self, combinations: List[IdeaCombination]) -> List[IdeaCombination]:
        """评估创意组合的质量"""
        for combination in combinations:
            # 新颖性评分 (基于领域差异和创意独特性)
            novelty_score = self._calculate_novelty_score(combination)
            
            # 可行性评分 (基于技术成熟度和资源需求)
            feasibility_score = self._calculate_feasibility_score(combination)
            
            # 影响潜力评分 (基于应用前景和社会价值)
            impact_potential = self._calculate_impact_potential(combination)
            
            combination.update({
                "novelty_score": novelty_score,
                "feasibility_score": feasibility_score,
                "impact_potential": impact_potential
            })
        
        return combinations
    
    def _calculate_novelty_score(self, combination: IdeaCombination) -> float:
        """计算新颖性评分"""
        field_a = combination["field_a"]
        field_b = combination["field_b"]
        
        # 不同领域结合的新颖性更高
        if field_a != field_b:
            base_score = 0.8
        else:
            base_score = 0.6
        
        # 添加一些随机变化以模拟复杂的新颖性评估
        random.seed(hash(combination["title"]) % 1000)
        variation = random.uniform(-0.2, 0.2)
        
        return max(0.1, min(1.0, base_score + variation))
    
    def _calculate_feasibility_score(self, combination: IdeaCombination) -> float:
        """计算可行性评分"""
        # 某些领域组合可行性更高
        high_feasibility_pairs = [
            ("计算机科学", "医学"),
            ("计算机科学", "生物学"),
            ("数学", "计算机科学"),
            ("物理学", "计算机科学")
        ]
        
        field_pair = (combination["field_a"], combination["field_b"])
        reverse_pair = (combination["field_b"], combination["field_a"])
        
        if field_pair in high_feasibility_pairs or reverse_pair in high_feasibility_pairs:
            base_score = 0.8
        else:
            base_score = 0.6
        
        # 添加随机变化
        random.seed(hash(combination["description"]) % 1000)
        variation = random.uniform(-0.15, 0.15)
        
        return max(0.2, min(1.0, base_score + variation))
    
    def _calculate_impact_potential(self, combination: IdeaCombination) -> float:
        """计算影响潜力评分"""
        # 涉及医学、环境科学的研究通常影响潜力更高
        high_impact_domains = ["医学", "环境科学", "生物学"]
        
        fields = [combination["field_a"], combination["field_b"]]
        impact_domains_count = sum(1 for field in fields if field in high_impact_domains)
        
        if impact_domains_count >= 2:
            base_score = 0.9
        elif impact_domains_count == 1:
            base_score = 0.7
        else:
            base_score = 0.6
        
        # 添加随机变化
        random.seed(hash(combination["combination_rationale"]) % 1000)
        variation = random.uniform(-0.1, 0.1)
        
        return max(0.3, min(1.0, base_score + variation))
