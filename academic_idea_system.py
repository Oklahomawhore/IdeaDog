import os
import logging
from typing import Dict, List, Any
from models.state import SystemState
from models.idea import ResearchIdea
from agents.input_parser import InputParserAgent
from agents.evaluator import EvaluatorAgent

from langgraph.graph import StateGraph, END, START

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AcademicIdeaSystem:
    """学术创意提案系统主类"""
    
    def __init__(self):
        """初始化系统组件"""
        logger.info("初始化学术创意提案系统")
        
        # 初始化各个代理
        graph = StateGraph(SystemState)

        # initialize agents or subgraphs
        self.input_parser = InputParserAgent()    
        self.evaluator = EvaluatorAgent()
        self.aplusb = APlusBAgent()
        self.reframe = ReframeAgent()
        self.gap_fill = GapFillAgent()
        self.new_benchmark = NewBenchmarkAgent()

        graph.add_node("input_parse", self.input_parser)
        graph.add_node("evaluator", self.evaluator)
        graph.add_node("aplusb", self.aplusb)
        graph.add_node("reframe", self.reframe)
        graph.add_node("gap_fill", self.gap_fill)
        graph.add_node("new_benchmark", self.new_benchmark)

        graph.add_edge(START, "input_parse")
        graph.add_conditional_edges("input_parse", "aplusb")
        graph.add_edge("input_parse", "reframe")
        graph.add_edge("input_parse", "gap_fill")
        graph.add_edge("input_parse", "new_benchmark")

        graph.add_edge("aplusb", "evaluator")
        graph.add_edge("reframe", "evaluator")
        graph.add_edge("gap_fill", "evaluator")
        graph.add_edge("new_benchmark", "evaluator")
        graph.add_edge("evaluator", END)

        self.graph = graph
        logger.info("系统初始化完成")
    
    def generate_ideas(self, research_interest: str) -> List[ResearchIdea]:
        """
        生成学术研究创意
        
        Args:
            research_interest: 用户感兴趣的研究领域描述
            
        Returns:
            生成的研究创意列表
        """
        logger.info(f"开始为研究兴趣生成创意: {research_interest}")
        
        try:
            # 初始化状态
            state = self._initialize_state(research_interest)
            
            # 执行工作流
            state = self._run_workflow(state)
            
            # 提取最终创意
            final_ideas = self._extract_final_ideas(state)
            
            logger.info(f"成功生成{len(final_ideas)}个研究创意")
            return final_ideas
            
        except Exception as e:
            logger.error(f"生成创意时发生错误: {e}")
            return []
    
    def _initialize_state(self, research_interest: str) -> SystemState:
        """初始化系统状态"""
        state = SystemState(
            research_interest=research_interest,
            primary_domain="",
            related_domains=[],
            primary_threads=[],
            interdisciplinary_threads=[],
            idea_combinations=[],
            final_ideas=[],
            messages=[],
            current_step="initialized",
            error_message=None
        )
        return state
    
    def _run_workflow(self, state: SystemState) -> SystemState:
        """运行完整的工作流"""
        logger.info("开始执行工作流")
        # 步骤1: 识别用户输入，转为可操作的研究方向
        for s in self.graph.stream(state):
            yield s
    
    def _extract_final_ideas(self, state: SystemState) -> List[ResearchIdea]:
        """从状态中提取最终的研究创意"""
        final_ideas_data = state.get("final_ideas", [])
        
        research_ideas = []
        for idea_data in final_ideas_data:
            research_idea = ResearchIdea(
                title=idea_data["title"],
                description=idea_data["description"],
                combined_fields=idea_data["combined_fields"],
                methodology=idea_data["methodology"],
                expected_outcomes=idea_data["expected_outcomes"],
                feasibility_score=idea_data["feasibility_score"],
                novelty_score=idea_data["novelty_score"],
                impact_potential=idea_data["impact_potential"]
            )
            research_ideas.append(research_idea)
        
        return research_ideas
    
    def get_system_state(self, research_interest: str) -> Dict[str, Any]:
        """获取系统处理某个研究兴趣的详细状态"""
        state = self._initialize_state(research_interest)
        state = self._run_workflow(state)
        return dict(state)
    
    def print_ideas_summary(self, ideas: List[ResearchIdea]):
        """打印创意摘要"""
        print("\n" + "="*60)
        print("🎓 学术创意提案系统 - 生成结果")
        print("="*60)
        
        for i, idea in enumerate(ideas, 1):
            print(f"\n【创意 {i}】")
            print(f"标题: {idea.title}")
            print(f"领域: {' × '.join(idea.combined_fields)}")
            print(f"描述: {idea.description}")
            print(f"研究方法: {idea.methodology}")
            print(f"预期成果: {idea.expected_outcomes}")
            print(f"评分 - 新颖性: {idea.novelty_score:.2f}/1.0, "
                  f"可行性: {idea.feasibility_score:.2f}/1.0, "
                  f"影响潜力: {idea.impact_potential:.2f}/1.0")
            print("-" * 50)
        
        if not ideas:
            print("未能生成研究创意，请检查输入或系统配置。")
    
    def export_ideas_to_file(self, ideas: List[ResearchIdea], filename: str = "research_ideas.txt"):
        """将创意导出到文件"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write("学术创意提案系统 - 生成结果\n")
                f.write("=" * 50 + "\n\n")
                
                for i, idea in enumerate(ideas, 1):
                    f.write(f"创意 {i}: {idea.title}\n")
                    f.write(f"研究领域: {' × '.join(idea.combined_fields)}\n")
                    f.write(f"描述: {idea.description}\n")
                    f.write(f"研究方法: {idea.methodology}\n")
                    f.write(f"预期成果: {idea.expected_outcomes}\n")
                    f.write(f"新颖性评分: {idea.novelty_score:.2f}/1.0\n")
                    f.write(f"可行性评分: {idea.feasibility_score:.2f}/1.0\n")
                    f.write(f"影响潜力: {idea.impact_potential:.2f}/1.0\n")
                    f.write("\n" + "-" * 50 + "\n\n")
            
            logger.info(f"创意已导出到文件: {filename}")
            return True
            
        except Exception as e:
            logger.error(f"导出文件时发生错误: {e}")
            return False
    
    def get_domain_insights(self, domain: str) -> Dict[str, Any]:
        """获取特定领域的研究洞察"""
        insights = {
            "domain": domain,
            "trending_topics": self.domain_searcher.get_trending_topics(domain),
            "research_methods": self.idea_combiner.research_methods.get(domain, []),
            "maturity_level": self.evaluator.domain_maturity.get(domain, 0.5),
            "resource_requirements": self.evaluator.resource_requirements.get(domain, {})
        }
        return insights
