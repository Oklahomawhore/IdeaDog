import logging
from typing import List
from models.state import SystemState, IdeaCombination
from models.idea import ResearchIdea


logger = logging.getLogger(__name__)


class EvaluatorAgent:
    """评估代理 - 评估创意的可行性、创新性和潜在影响"""
    
    def __init__(self):
        # 评估标准权重
        self.evaluation_weights = {
            "novelty": 0.35,      # 新颖性权重
            "feasibility": 0.35,  # 可行性权重
            "impact": 0.30        # 影响潜力权重
        }
        
        # 各领域的研究成熟度
        self.domain_maturity = {
            "计算机科学": 0.8,
            "医学": 0.9,
            "生物学": 0.7,
            "物理学": 0.8,
            "数学": 0.9,
            "经济学": 0.8,
            "心理学": 0.7,
            "材料科学": 0.6,
            "环境科学": 0.6,
            "社会学": 0.7
        }
        
        # 资源需求评估
        self.resource_requirements = {
            "计算机科学": {"设备": 0.6, "人力": 0.7, "时间": 0.6},
            "医学": {"设备": 0.9, "人力": 0.8, "时间": 0.9},
            "生物学": {"设备": 0.8, "人力": 0.7, "时间": 0.8},
            "物理学": {"设备": 0.9, "人力": 0.7, "时间": 0.7},
            "数学": {"设备": 0.3, "人力": 0.8, "时间": 0.5}
        }
    
    def evaluate_ideas(self, state: SystemState) -> SystemState:
        """
        评估和筛选最终的研究创意
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info("开始评估创意")
        
        idea_combinations = state.get("idea_combinations", [])
        
        # 转换为ResearchIdea对象并进行详细评估
        final_ideas = []
        for combination in idea_combinations:
            research_idea = self._convert_to_research_idea(combination)
            
            # 重新计算综合评分
            research_idea = self._detailed_evaluation(research_idea)
            
            final_ideas.append(research_idea)
        
        # 按综合评分排序
        final_ideas.sort(
            key=lambda x: (x.novelty_score * self.evaluation_weights["novelty"] +
                          x.feasibility_score * self.evaluation_weights["feasibility"] +
                          x.impact_potential * self.evaluation_weights["impact"]),
            reverse=True
        )
        
        # 生成评估报告
        evaluation_report = self._generate_evaluation_report(final_ideas[:5])
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "final_ideas": [self._idea_to_dict(idea) for idea in final_ideas[:5]],
            "current_step": "evaluation_completed",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"完成创意评估，筛选出{len(final_ideas[:5])}个优质创意"},
                {"role": "assistant", "content": evaluation_report}
            ]
        })
        
        logger.info(f"创意评估完成，筛选出{len(final_ideas[:5])}个优质创意")
        return updated_state
    
    def _convert_to_research_idea(self, combination: IdeaCombination) -> ResearchIdea:
        """将创意组合转换为研究创意对象"""
        # 生成研究方法
        methodology = self._generate_methodology(combination)
        
        # 生成预期成果
        expected_outcomes = self._generate_expected_outcomes(combination)
        
        research_idea = ResearchIdea(
            title=combination["title"],
            description=combination["description"],
            combined_fields=[combination["field_a"], combination["field_b"]],
            methodology=methodology,
            expected_outcomes=expected_outcomes,
            feasibility_score=combination["feasibility_score"],
            novelty_score=combination["novelty_score"],
            impact_potential=combination["impact_potential"]
        )
        
        return research_idea
    
    def _generate_methodology(self, combination: IdeaCombination) -> str:
        """生成研究方法"""
        field_a = combination["field_a"]
        field_b = combination["field_b"]
        
        # 基于领域组合生成研究方法
        methodology_templates = {
            ("计算机科学", "医学"): "采用机器学习算法分析医疗数据，结合临床专家知识构建智能诊断模型",
            ("计算机科学", "生物学"): "运用生物信息学方法和深度学习技术分析生物大数据",
            ("物理学", "计算机科学"): "建立物理模型并通过计算仿真验证，结合理论分析和数值实验",
            ("数学", "计算机科学"): "构建数学理论框架，通过算法实现和计算实验验证理论结果",
        }
        
        # 查找匹配的方法模板
        for (domain_a, domain_b), template in methodology_templates.items():
            if (field_a == domain_a and field_b == domain_b) or (field_a == domain_b and field_b == domain_a):
                return template
        
        # 默认方法
        return f"采用{field_a}和{field_b}的交叉研究方法，通过理论分析、实验验证和数据分析相结合的方式进行研究"
    
    def _generate_expected_outcomes(self, combination: IdeaCombination) -> str:
        """生成预期成果"""
        outcomes = [
            "发表高质量学术论文",
            "开发创新技术或方法",
            "形成可应用的解决方案",
            "建立新的理论框架",
            "推动跨学科合作"
        ]
        
        # 根据领域特点选择预期成果
        field_a = combination["field_a"]
        field_b = combination["field_b"]
        
        specific_outcomes = []
        if "计算机科学" in [field_a, field_b]:
            specific_outcomes.append("开发原型系统或算法")
        if "医学" in [field_a, field_b]:
            specific_outcomes.append("提供临床应用价值")
        if "生物学" in [field_a, field_b]:
            specific_outcomes.append("揭示生物学机制")
        
        if specific_outcomes:
            return "；".join(outcomes[:2] + specific_outcomes)
        else:
            return "；".join(outcomes[:3])
    
    def _detailed_evaluation(self, idea: ResearchIdea) -> ResearchIdea:
        """对研究创意进行详细评估"""
        # 重新评估可行性
        feasibility = self._evaluate_feasibility(idea)
        
        # 重新评估新颖性
        novelty = self._evaluate_novelty(idea)
        
        # 重新评估影响潜力
        impact = self._evaluate_impact_potential(idea)
        
        # 更新评分
        idea.feasibility_score = feasibility
        idea.novelty_score = novelty
        idea.impact_potential = impact
        
        return idea
    
    def _evaluate_feasibility(self, idea: ResearchIdea) -> float:
        """详细评估可行性"""
        scores = []
        
        for field in idea.combined_fields:
            # 技术成熟度
            maturity = self.domain_maturity.get(field, 0.5)
            scores.append(maturity)
            
            # 资源需求
            resources = self.resource_requirements.get(field, {"设备": 0.7, "人力": 0.7, "时间": 0.7})
            resource_score = 1.0 - (sum(resources.values()) / len(resources))  # 需求越低，可行性越高
            scores.append(resource_score)
        
        # 跨学科合作难度（跨学科项目通常更具挑战性）
        if len(set(idea.combined_fields)) > 1:
            interdisciplinary_penalty = 0.1
        else:
            interdisciplinary_penalty = 0.0
        
        base_feasibility = sum(scores) / len(scores)
        final_feasibility = max(0.1, base_feasibility - interdisciplinary_penalty)
        
        return min(1.0, final_feasibility)
    
    def _evaluate_novelty(self, idea: ResearchIdea) -> float:
        """详细评估新颖性"""
        # 领域组合的新颖性
        unique_fields = set(idea.combined_fields)
        if len(unique_fields) > 1:
            field_novelty = 0.8
        else:
            field_novelty = 0.6
        
        # 方法创新性（基于描述中的关键词）
        innovation_keywords = ["创新", "新", "首次", "突破", "革命性", "前沿"]
        method_novelty = 0.5
        for keyword in innovation_keywords:
            if keyword in idea.description:
                method_novelty += 0.1
        
        method_novelty = min(1.0, method_novelty)
        
        # 综合新颖性评分
        overall_novelty = (field_novelty * 0.6 + method_novelty * 0.4)
        
        return max(0.1, min(1.0, overall_novelty))
    
    def _evaluate_impact_potential(self, idea: ResearchIdea) -> float:
        """详细评估影响潜力"""
        # 应用领域的社会价值
        high_impact_fields = ["医学", "环境科学", "生物学", "材料科学"]
        medium_impact_fields = ["计算机科学", "物理学", "经济学"]
        
        impact_scores = []
        for field in idea.combined_fields:
            if field in high_impact_fields:
                impact_scores.append(0.9)
            elif field in medium_impact_fields:
                impact_scores.append(0.7)
            else:
                impact_scores.append(0.6)
        
        base_impact = sum(impact_scores) / len(impact_scores)
        
        # 跨学科研究通常有更高的创新潜力
        if len(set(idea.combined_fields)) > 1:
            interdisciplinary_bonus = 0.1
        else:
            interdisciplinary_bonus = 0.0
        
        final_impact = min(1.0, base_impact + interdisciplinary_bonus)
        
        return max(0.2, final_impact)
    
    def _generate_evaluation_report(self, top_ideas: List[ResearchIdea]) -> str:
        """生成评估报告"""
        report = "## 创意评估报告\n\n"
        
        for i, idea in enumerate(top_ideas, 1):
            comprehensive_score = (
                idea.novelty_score * self.evaluation_weights["novelty"] +
                idea.feasibility_score * self.evaluation_weights["feasibility"] +
                idea.impact_potential * self.evaluation_weights["impact"]
            )
            
            report += f"### {i}. {idea.title}\n"
            report += f"**综合评分**: {comprehensive_score:.2f}/1.0\n"
            report += f"**新颖性**: {idea.novelty_score:.2f} | "
            report += f"**可行性**: {idea.feasibility_score:.2f} | "
            report += f"**影响潜力**: {idea.impact_potential:.2f}\n"
            report += f"**研究领域**: {' × '.join(idea.combined_fields)}\n"
            report += f"**描述**: {idea.description}\n\n"
        
        return report
    
    def _idea_to_dict(self, idea: ResearchIdea) -> dict:
        """将ResearchIdea对象转换为字典"""
        return {
            "title": idea.title,
            "description": idea.description,
            "combined_fields": idea.combined_fields,
            "methodology": idea.methodology,
            "expected_outcomes": idea.expected_outcomes,
            "feasibility_score": idea.feasibility_score,
            "novelty_score": idea.novelty_score,
            "impact_potential": idea.impact_potential
        }
