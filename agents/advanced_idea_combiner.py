"""
高级创意组合器 - 支持四种创意模式的生成
1. Method Combination: 结合方法A和方法B
2. Problem Reframing: 重新定义问题并解决被忽视的挑战
3. Gap Filling: 识别并填补研究空白
4. New Benchmark: 提出新的评估基准或设置
"""

import logging
import random
from typing import List, Dict, Any
from datetime import datetime

from models.state import SystemState, IdeaCombination, CandidateMethodModel
from models.idea_patterns import (
    IdeaPatternType, 
    MethodOrModel, 
    MethodCombinationIdea,
    ProblemReframingIdea,
    GapFillingIdea,
    NewBenchmarkIdea,
    PatternBasedResearchIdea,
    IdeaPatternMatcher
)

logger = logging.getLogger(__name__)


class AdvancedIdeaCombinerAgent:
    """高级创意组合代理 - 支持多种创意模式"""
    
    def __init__(self):
        self.pattern_matcher = IdeaPatternMatcher()
        
        # 方法组合的整合策略  
        self.combination_strategies = [
            "串行组合 - 方法A的输出作为方法B的输入",
            "并行组合 - 同时运行两种方法并融合结果", 
            "层次组合 - 在不同抽象层次应用不同方法",
            "自适应组合 - 根据数据特征动态选择方法",
            "权重融合 - 基于性能加权组合两种方法",
            "注意力机制组合 - 使用注意力决定何时使用哪种方法"
        ]
        
        # 问题重构的常见类型
        self.problem_reframing_types = [
            "放宽不切实际的假设",
            "引入被忽视的约束条件", 
            "重新定义评估指标",
            "扩展问题的适用范围",
            "考虑动态环境因素",
            "整合多个相关子问题"
        ]
        
        # 研究空白的来源类型
        self.gap_sources = [
            "论文未来工作部分明确提及",
            "文献综述中发现的空白",
            "方法论比较分析的缺失", 
            "跨学科应用的缺乏",
            "实际应用与理论研究的差距",
            "新兴技术带来的机会"
        ]
        
        # 基准问题的常见类型
        self.benchmark_issues = [
            "数据集规模或多样性不足",
            "评估指标不够全面",
            "测试场景过于理想化",
            "缺乏对抗性样本测试",
            "忽略计算效率评估",
            "缺乏长期稳定性测试"
        ]
    
    def combine_ideas_with_patterns(self, state: SystemState) -> SystemState:
        """
        基于模式生成创意组合
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info("开始基于模式的创意组合")
        
        candidate_methods = state.get("candidate_methods", [])
        suggested_patterns = state.get("suggested_patterns", [])
        research_interest = state["research_interest"]
        
        # 如果没有推荐模式，基于研究兴趣推荐
        if not suggested_patterns:
            suggested_patterns = [p.value for p in self.pattern_matcher.suggest_pattern_for_interest(research_interest)]
        
        idea_combinations = []
        
        # 为每种模式生成创意
        for pattern_type_str in suggested_patterns:
            pattern_type = IdeaPatternType(pattern_type_str)
            
            if pattern_type == IdeaPatternType.METHOD_COMBINATION:
                combinations = self._generate_method_combination_ideas(candidate_methods, state)
            elif pattern_type == IdeaPatternType.PROBLEM_REFRAMING:
                combinations = self._generate_problem_reframing_ideas(candidate_methods, state)
            elif pattern_type == IdeaPatternType.GAP_FILLING:
                combinations = self._generate_gap_filling_ideas(candidate_methods, state)
            elif pattern_type == IdeaPatternType.NEW_BENCHMARK:
                combinations = self._generate_new_benchmark_ideas(candidate_methods, state)
            else:
                combinations = []
            
            idea_combinations.extend(combinations)
        
        # 评估和排序
        idea_combinations = self._evaluate_pattern_based_combinations(idea_combinations)
        idea_combinations.sort(
            key=lambda x: (x["novelty_score"] + x["feasibility_score"] + x["impact_potential"]) / 3,
            reverse=True
        )
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "idea_combinations": idea_combinations[:10],  # 保留前10个最佳创意
            "suggested_patterns": suggested_patterns,
            "current_step": "pattern_based_ideas_combined",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"基于{len(suggested_patterns)}种模式生成了{len(idea_combinations)}个创意组合"}
            ]
        })
        
        logger.info(f"基于模式的创意组合完成，生成{len(idea_combinations)}个组合")
        return updated_state
    
    def _generate_method_combination_ideas(self, candidate_methods: List[CandidateMethodModel], 
                                         state: SystemState) -> List[IdeaCombination]:
        """生成方法组合创意"""
        combinations = []
        research_interest = state["research_interest"]
        
        # 如果输入是具体方法，寻找互补方法
        if self._is_method_input(research_interest):
            # 为每个候选方法寻找互补方法
            for i, method_a in enumerate(candidate_methods[:4]):
                for j, method_b in enumerate(candidate_methods[i+1:5], i+1):
                    if self._methods_are_complementary(method_a, method_b):
                        combination = self._create_method_combination(method_a, method_b)
                        combinations.append(combination)
        else:
            # 如果输入是任务/通用路径，从文献中找到方法A和B
            for i, method_a in enumerate(candidate_methods[:3]):
                for j, method_b in enumerate(candidate_methods[i+1:4], i+1):
                    combination = self._create_method_combination(method_a, method_b)
                    combinations.append(combination)
        
        return combinations
    
    def _generate_problem_reframing_ideas(self, candidate_methods: List[CandidateMethodModel], 
                                        state: SystemState) -> List[IdeaCombination]:
        """生成问题重构创意"""
        combinations = []
        
        # 识别热门研究问题和解决方案
        for method in candidate_methods[:4]:
            # 假设每个方法解决了一个热门问题
            combination = self._create_problem_reframing_combination(method, state)
            combinations.append(combination)
        
        return combinations
    
    def _generate_gap_filling_ideas(self, candidate_methods: List[CandidateMethodModel], 
                                  state: SystemState) -> List[IdeaCombination]:
        """生成空白填补创意"""
        combinations = []
        research_area = state["primary_domain"]
        
        # 从文献综述中识别研究空白
        for i, method in enumerate(candidate_methods[:5]):
            # 基于现有方法的局限性识别空白
            combination = self._create_gap_filling_combination(method, research_area)
            combinations.append(combination)
        
        return combinations
    
    def _generate_new_benchmark_ideas(self, candidate_methods: List[CandidateMethodModel], 
                                    state: SystemState) -> List[IdeaCombination]:
        """生成新基准创意"""
        combinations = []
        research_area = state["primary_domain"]
        
        # 为每个方法领域识别基准问题
        for method in candidate_methods[:4]:
            combination = self._create_new_benchmark_combination(method, research_area)
            combinations.append(combination)
        
        return combinations
    
    def _is_method_input(self, research_interest: str) -> bool:
        """判断输入是否为具体方法"""
        method_indicators = [
            "算法", "方法", "模型", "网络", "架构", "技术", "策略", 
            "transformer", "cnn", "lstm", "gan", "vae", "bert"
        ]
        return any(indicator in research_interest.lower() for indicator in method_indicators)
    
    def _create_method_combination(self, method_a: CandidateMethodModel, 
                                 method_b: CandidateMethodModel) -> IdeaCombination:
        """创建方法组合"""
        combination_strategy = random.choice(self.combination_strategies)
        
        title = f"{method_a['name']}与{method_b['name']}的组合方法"
        
        description = (
            f"结合{method_a['name']}和{method_b['name']}的优势，"
            f"通过{combination_strategy}创建新的组合方法。"
            f"该方法旨在发挥两种方法的协同效应，实现性能提升。"
        )
        
        # 分析互补性
        complementary_analysis = self._analyze_complementarity(method_a, method_b)
        
        combination = IdeaCombination(
            title=title,
            description=description,
            field_a=method_a["domain"],
            field_b=method_b["domain"],
            combination_rationale=f"通过{combination_strategy}实现方法组合: {complementary_analysis}",
            novelty_score=0.0,
            feasibility_score=0.0,
            impact_potential=0.0,
            pattern_type=IdeaPatternType.METHOD_COMBINATION.value
        )
        
        return combination
    
    def _create_problem_reframing_combination(self, method: CandidateMethodModel, 
                                            state: SystemState) -> IdeaCombination:
        """创建问题重构组合"""
        reframing_type = random.choice(self.problem_reframing_types)
        
        # 构造原始问题
        original_problem = f"{method['name']}解决的经典问题"
        
        title = f"重构{method['domain']}中的{method['name']}问题"
        
        description = (
            f"识别{method['name']}在解决{original_problem}时的假设缺陷，"
            f"通过{reframing_type}重新定义问题。"
            f"新的问题定义明确地整合了之前被忽视的挑战，"
            f"为该领域带来更现实和全面的研究方向。"
        )
        
        # 生成具体的误假设和批判性缺陷
        misassumptions = [
            "假设数据分布是静态不变的",
            "忽略了实际应用中的噪声干扰",
            "假设标注数据充足且准确",
            "忽略了计算资源的限制",
            "假设测试环境与训练环境一致"
        ]
        
        critical_flaw = random.choice(misassumptions)
        
        combination = IdeaCombination(
            title=title,
            description=description,
            field_a=method["domain"],
            field_b=method["domain"],
            combination_rationale=f"识别关键缺陷: {critical_flaw}，并通过{reframing_type}重构问题",
            novelty_score=0.0,
            feasibility_score=0.0,
            impact_potential=0.0,
            pattern_type=IdeaPatternType.PROBLEM_REFRAMING.value
        )
        
        return combination
    
    def _create_gap_filling_combination(self, method: CandidateMethodModel, 
                                      research_area: str) -> IdeaCombination:
        """创建空白填补组合"""
        gap_source = random.choice(self.gap_sources)
        
        title = f"填补{research_area}中{method['name']}相关的研究空白"
        
        # 基于方法的弱点识别空白
        weaknesses = method.get("weaknesses", ["性能限制", "适用性问题"])
        identified_gap = f"缺乏针对{weaknesses[0]}的系统性解决方案"
        
        description = (
            f"通过{gap_source}识别出{research_area}领域中的重要研究空白: {identified_gap}。"
            f"现有的{method['name']}方法虽然在某些方面表现良好，"
            f"但在{weaknesses[0]}方面仍有显著不足。"
            f"本研究提出系统性的解决方案来填补这一空白。"
        )
        
        combination = IdeaCombination(
            title=title,
            description=description,
            field_a=research_area,
            field_b=research_area,
            combination_rationale=f"基于{gap_source}识别的空白: {identified_gap}",
            novelty_score=0.0,
            feasibility_score=0.0,
            impact_potential=0.0,
            pattern_type=IdeaPatternType.GAP_FILLING.value
        )
        
        return combination
    
    def _create_new_benchmark_combination(self, method: CandidateMethodModel, 
                                        research_area: str) -> IdeaCombination:
        """创建新基准组合"""
        benchmark_issue = random.choice(self.benchmark_issues)
        
        title = f"为{research_area}中的{method['name']}建立新评估基准"
        
        # 识别现有基准的问题
        existing_benchmark = f"{method['domain']}标准测试集"
        
        description = (
            f"分析现有{existing_benchmark}在评估{method['name']}时的局限性，"
            f"特别是{benchmark_issue}的问题。"
            f"提出更全面、更现实的新评估基准，"
            f"能够更好地反映方法在实际应用中的表现。"
        )
        
        # 提出改进建议
        improvements = [
            "增加多样化的测试场景",
            "引入对抗性样本测试",
            "加入计算效率评估",
            "设计长期稳定性测试",
            "包含实际部署环境测试"
        ]
        
        proposed_improvement = random.choice(improvements)
        
        combination = IdeaCombination(
            title=title,
            description=description,
            field_a=research_area,
            field_b=research_area,
            combination_rationale=f"解决{benchmark_issue}通过{proposed_improvement}",
            novelty_score=0.0,
            feasibility_score=0.0,
            impact_potential=0.0,
            pattern_type=IdeaPatternType.NEW_BENCHMARK.value
        )
        
        return combination
    
    def _methods_are_complementary(self, method_a: CandidateMethodModel, 
                                 method_b: CandidateMethodModel) -> bool:
        """判断两个方法是否具有互补性"""
        # 简单的互补性检查：不同领域或者有不同的优势
        different_domains = method_a["domain"] != method_b["domain"]
        
        strengths_a = set(method_a.get("strengths", []))
        strengths_b = set(method_b.get("strengths", []))
        different_strengths = len(strengths_a.intersection(strengths_b)) < len(strengths_a.union(strengths_b)) * 0.5
        
        return different_domains or different_strengths
    
    def _analyze_complementarity(self, method_a: CandidateMethodModel, 
                               method_b: CandidateMethodModel) -> str:
        """分析两个方法的互补性"""
        strengths_a = method_a.get("strengths", [])
        strengths_b = method_b.get("strengths", [])
        weaknesses_a = method_a.get("weaknesses", [])
        weaknesses_b = method_b.get("weaknesses", [])
        
        complementarity_points = []
        
        # 检查A的弱点是否被B的强项覆盖
        for weakness in weaknesses_a:
            for strength in strengths_b:
                if any(word in strength.lower() for word in weakness.lower().split()):
                    complementarity_points.append(f"B的{strength}可以弥补A的{weakness}")
        
        # 检查B的弱点是否被A的强项覆盖
        for weakness in weaknesses_b:
            for strength in strengths_a:
                if any(word in strength.lower() for word in weakness.lower().split()):
                    complementarity_points.append(f"A的{strength}可以弥补B的{weakness}")
        
        if complementarity_points:
            return "; ".join(complementarity_points[:2])  # 只返回前两个要点
        else:
            return "两种方法在不同方面具有优势，可以形成互补"
    
    def _evaluate_pattern_based_combinations(self, combinations: List[IdeaCombination]) -> List[IdeaCombination]:
        """评估基于模式的创意组合"""
        for combination in combinations:
            pattern_type = combination.get("pattern_type", "")
            
            # 根据不同模式调整评分策略
            if pattern_type == IdeaPatternType.METHOD_COMBINATION.value:
                novelty_score = self._calculate_method_combination_novelty(combination)
                feasibility_score = self._calculate_method_combination_feasibility(combination)
                impact_potential = self._calculate_method_combination_impact(combination)
            
            elif pattern_type == IdeaPatternType.PROBLEM_REFRAMING.value:
                novelty_score = self._calculate_problem_reframing_novelty(combination)
                feasibility_score = self._calculate_problem_reframing_feasibility(combination)
                impact_potential = self._calculate_problem_reframing_impact(combination)
            
            elif pattern_type == IdeaPatternType.GAP_FILLING.value:
                novelty_score = self._calculate_gap_filling_novelty(combination)
                feasibility_score = self._calculate_gap_filling_feasibility(combination)
                impact_potential = self._calculate_gap_filling_impact(combination)
                
            elif pattern_type == IdeaPatternType.NEW_BENCHMARK.value:
                novelty_score = self._calculate_new_benchmark_novelty(combination)
                feasibility_score = self._calculate_new_benchmark_feasibility(combination)
                impact_potential = self._calculate_new_benchmark_impact(combination)
            
            else:
                # 默认评分
                novelty_score = 0.6
                feasibility_score = 0.6
                impact_potential = 0.6
            
            combination.update({
                "novelty_score": novelty_score,
                "feasibility_score": feasibility_score,
                "impact_potential": impact_potential
            })
        
        return combinations
    
    def _calculate_method_combination_novelty(self, combination: IdeaCombination) -> float:
        """计算方法组合的新颖性"""
        base_score = 0.8  # 方法组合通常具有较高新颖性
        random.seed(hash(combination["title"]) % 1000)
        variation = random.uniform(-0.1, 0.15)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_method_combination_feasibility(self, combination: IdeaCombination) -> float:
        """计算方法组合的可行性"""
        base_score = 0.65  # 方法组合的技术挑战中等  
        random.seed(hash(combination["description"]) % 1000)
        variation = random.uniform(-0.2, 0.2)
        return max(0.2, min(1.0, base_score + variation))
    
    def _calculate_method_combination_impact(self, combination: IdeaCombination) -> float:
        """计算方法组合的影响潜力"""
        base_score = 0.75  # 成功的方法组合影响较大
        random.seed(hash(combination["combination_rationale"]) % 1000)
        variation = random.uniform(-0.15, 0.2)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_problem_reframing_novelty(self, combination: IdeaCombination) -> float:
        """计算问题重构的新颖性"""
        base_score = 0.85  # 问题重构具有很高新颖性
        random.seed(hash(combination["title"]) % 1000)
        variation = random.uniform(-0.1, 0.1)
        return max(0.4, min(1.0, base_score + variation))
    
    def _calculate_problem_reframing_feasibility(self, combination: IdeaCombination) -> float:
        """计算问题重构的可行性"""
        base_score = 0.6  # 问题重构需要深入理解，挑战较大
        random.seed(hash(combination["description"]) % 1000)
        variation = random.uniform(-0.2, 0.25)
        return max(0.2, min(1.0, base_score + variation))
    
    def _calculate_problem_reframing_impact(self, combination: IdeaCombination) -> float:
        """计算问题重构的影响潜力"""
        base_score = 0.9  # 成功的问题重构影响巨大
        random.seed(hash(combination["combination_rationale"]) % 1000)
        variation = random.uniform(-0.1, 0.05)
        return max(0.4, min(1.0, base_score + variation))
    
    def _calculate_gap_filling_novelty(self, combination: IdeaCombination) -> float:
        """计算空白填补的新颖性"""
        base_score = 0.75  # 填补空白具有较高新颖性
        random.seed(hash(combination["title"]) % 1000)
        variation = random.uniform(-0.15, 0.2)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_gap_filling_feasibility(self, combination: IdeaCombination) -> float:
        """计算空白填补的可行性"""
        base_score = 0.7  # 填补明确空白通常较可行
        random.seed(hash(combination["description"]) % 1000)
        variation = random.uniform(-0.15, 0.2)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_gap_filling_impact(self, combination: IdeaCombination) -> float:
        """计算空白填补的影响潜力"""
        base_score = 0.8  # 填补重要空白影响显著
        random.seed(hash(combination["combination_rationale"]) % 1000)
        variation = random.uniform(-0.1, 0.15)
        return max(0.4, min(1.0, base_score + variation))
    
    def _calculate_new_benchmark_novelty(self, combination: IdeaCombination) -> float:
        """计算新基准的新颖性"""
        base_score = 0.7  # 新基准具有中高新颖性
        random.seed(hash(combination["title"]) % 1000)
        variation = random.uniform(-0.15, 0.2)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_new_benchmark_feasibility(self, combination: IdeaCombination) -> float:
        """计算新基准的可行性"""
        base_score = 0.75  # 建立新基准相对可行
        random.seed(hash(combination["description"]) % 1000)  
        variation = random.uniform(-0.15, 0.2)
        return max(0.3, min(1.0, base_score + variation))
    
    def _calculate_new_benchmark_impact(self, combination: IdeaCombination) -> float:
        """计算新基准的影响潜力"""
        base_score = 0.85  # 好的基准对领域影响很大
        random.seed(hash(combination["combination_rationale"]) % 1000)
        variation = random.uniform(-0.1, 0.1) 
        return max(0.4, min(1.0, base_score + variation))
