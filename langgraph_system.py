"""
基于LangGraph的学术创意提案系统
使用多代理工作流生成A+B类型的研究创意
"""

import os
import logging
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv
from PIL import Image

# 加载环境变量
load_dotenv()

try:
    from langgraph.graph import StateGraph, START, END
    from langgraph.graph.message import add_messages
    from langchain_openai import ChatOpenAI
    from typing import Annotated, TypedDict
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False
    
from models.state import SystemState
from models.idea import ResearchIdea
from models.idea_patterns import IdeaPatternType, PatternBasedResearchIdea, IdeaPatternMatcher
from agents.input_parser import InputParserAgent
from agents.domain_searcher import DomainSearcherAgent
from agents.interdisciplinary_searcher import InterdisciplinarySearcherAgent
from agents.idea_combiner import IdeaCombinerAgent
from agents.advanced_idea_combiner import AdvancedIdeaCombinerAgent
from agents.method_extractor import MethodModelExtractor
from agents.evaluator import EvaluatorAgent

logger = logging.getLogger(__name__)


class LangGraphAcademicSystem:
    """基于LangGraph的学术创意提案系统"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        self.openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        
        if not LANGGRAPH_AVAILABLE:
            logger.warning("LangGraph不可用，将使用基础版本系统")
            self.use_langgraph = False
            self._init_basic_system()
        else:
            self.use_langgraph = True
            self._init_langgraph_system()
    
    def _init_basic_system(self):
        """初始化基础系统（不使用LangGraph）"""
        from academic_idea_system import AcademicIdeaSystem
        self.basic_system = AcademicIdeaSystem()
        logger.info("使用基础版本学术创意系统")
    
    def _init_langgraph_system(self):
        """初始化LangGraph系统"""
        logger.info("初始化LangGraph学术创意系统")
        
        # 初始化LLM
        if self.openai_api_key:
            self.llm = ChatOpenAI(
                api_key=self.openai_api_key,
                base_url=self.openai_base_url,
                model="deepseek-reasoner",
                temperature=0.7
            )
        else:
            logger.warning("未提供OpenAI API密钥，某些功能可能受限")
            self.llm = None
        
        # 初始化代理
        self.input_parser = InputParserAgent(openai_api_key=self.openai_api_key)
        self.domain_searcher = DomainSearcherAgent(
            openai_api_key=self.openai_api_key,
            enable_pdf_analysis=True  # 启用PDF分析
        )
        self.interdisciplinary_searcher = InterdisciplinarySearcherAgent()
        self.idea_combiner = IdeaCombinerAgent()
        self.advanced_idea_combiner = AdvancedIdeaCombinerAgent()
        self.method_extractor = MethodModelExtractor(
            enable_pdf_analysis=True  # 启用PDF分析
        )
        self.evaluator = EvaluatorAgent()
        self.pattern_matcher = IdeaPatternMatcher()
        
        # 构建LangGraph工作流
        self.graph = self._build_graph()
        self.compiled_graph = self.graph.compile()

        image_data = self.compiled_graph.get_graph().draw_mermaid_png()
        with open("langgraph_workflow.png", "wb") as f:
            f.write(image_data)

        logger.info("LangGraph系统初始化完成")
    
    def _build_graph(self) -> StateGraph:
        """构建LangGraph工作流"""
        # 定义状态
        class GraphState(TypedDict):
            research_interest: str
            primary_domain: str
            related_domains: List[str]
            suggested_patterns: List[str]
            primary_threads: List[Dict]
            interdisciplinary_threads: List[Dict]
            candidate_methods: List[Dict]
            idea_combinations: List[Dict]
            final_ideas: List[Dict]
            messages: Annotated[list, add_messages]
            current_step: str
            error_message: Optional[str]
        
        # 创建状态图
        graph_builder = StateGraph(GraphState)
        
        # 添加节点
        graph_builder.add_node("parse_input", self._parse_input_node)
        graph_builder.add_node("search_primary", self._search_primary_node)
        graph_builder.add_node("search_interdisciplinary", self._search_interdisciplinary_node)
        graph_builder.add_node("extract_methods", self._extract_methods_node)
        graph_builder.add_node("combine_ideas", self._combine_ideas_node)
        graph_builder.add_node("evaluate_ideas", self._evaluate_ideas_node)
        
        # 添加边（工作流路径）
        graph_builder.add_edge(START, "parse_input")
        graph_builder.add_edge("parse_input", "search_primary")
        graph_builder.add_edge("search_primary", "search_interdisciplinary")
        graph_builder.add_edge("search_interdisciplinary", "extract_methods")
        graph_builder.add_edge("extract_methods", "combine_ideas")
        graph_builder.add_edge("combine_ideas", "evaluate_ideas")
        graph_builder.add_edge("evaluate_ideas", END)
        
        return graph_builder
    
    def _parse_input_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """输入解析节点"""
        logger.info("执行输入解析节点")
        system_state = SystemState(**state)
        updated_state = self.input_parser.parse_input(system_state)
        
        # 添加创意模式推荐
        research_interest = state["research_interest"]
        suggested_patterns = [p.value for p in self.pattern_matcher.suggest_pattern_for_interest(research_interest)]
        updated_state["suggested_patterns"] = suggested_patterns
        
        logger.info(f"推荐的创意模式: {suggested_patterns}")
        return dict(updated_state)
    
    def _search_primary_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """主要领域搜索节点"""
        logger.info("执行主要领域搜索节点")
        system_state = SystemState(**state)
        updated_state = self.domain_searcher.search_primary_domain(system_state)
        return dict(updated_state)
    
    def _search_interdisciplinary_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """跨学科搜索节点"""
        logger.info("执行跨学科搜索节点")
        system_state = SystemState(**state)
        updated_state = self.interdisciplinary_searcher.search_interdisciplinary_threads(system_state)
        return dict(updated_state)
    
    def _extract_methods_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """方法/模型提取节点"""
        logger.info("执行方法/模型提取节点")
        system_state = SystemState(**state)
        
        # 从所有研究线索中提取候选方法
        all_threads = system_state.get("primary_threads", []) + system_state.get("interdisciplinary_threads", [])
        candidate_methods = self.method_extractor.extract_methods_from_threads(all_threads)
        
        updated_state = dict(system_state)
        updated_state["candidate_methods"] = [dict(method) for method in candidate_methods]
        updated_state["current_step"] = "methods_extracted"
        
        logger.info(f"提取到{len(candidate_methods)}个候选方法/模型")
        return updated_state
    
    def _combine_ideas_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """创意组合节点 - 使用高级模式生成器"""
        logger.info("执行创意组合节点")
        system_state = SystemState(**state)
        
        # 使用高级创意组合器生成基于模式的创意
        updated_state = self.advanced_idea_combiner.combine_ideas_with_patterns(system_state)
        return dict(updated_state)
    
    def _evaluate_ideas_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """创意评估节点"""
        logger.info("执行创意评估节点")
        system_state = SystemState(**state)
        updated_state = self.evaluator.evaluate_ideas(system_state)
        return dict(updated_state)
    
    def generate_ideas(self, research_interest: str) -> List[ResearchIdea]:
        """
        生成研究创意
        
        Args:
            research_interest: 研究兴趣描述
            
        Returns:
            研究创意列表
        """
        if not self.use_langgraph:
            # 使用基础系统
            return self.basic_system.generate_ideas(research_interest)
        
        try:
            # 初始化状态
            initial_state = {
                "research_interest": research_interest,
                "primary_domain": "",
                "related_domains": [],
                "suggested_patterns": [],
                "primary_threads": [],
                "interdisciplinary_threads": [],
                "candidate_methods": [],
                "idea_combinations": [],
                "final_ideas": [],
                "messages": [],
                "current_step": "initialized",
                "error_message": None
            }
            
            # 执行LangGraph工作流
            logger.info(f"开始LangGraph工作流，研究兴趣: {research_interest}")
            final_state = self.compiled_graph.invoke(initial_state)
            
            # 提取结果
            final_ideas_data = final_state.get("final_ideas", [])
            research_ideas = []
            
            for idea_data in final_ideas_data:
                research_idea = ResearchIdea(
                    title=idea_data.get("title", "未命名创意"),
                    description=idea_data.get("description", ""),
                    combined_fields=idea_data.get("combined_fields", []),
                    methodology=idea_data.get("methodology", ""),
                    expected_outcomes=idea_data.get("expected_outcomes", ""),
                    feasibility_score=idea_data.get("feasibility_score", 0.5),
                    novelty_score=idea_data.get("novelty_score", 0.5),
                    impact_potential=idea_data.get("impact_potential", 0.5)
                )
                research_ideas.append(research_idea)
            
            logger.info(f"LangGraph工作流完成，生成{len(research_ideas)}个创意")
            return research_ideas
            
        except Exception as e:
            logger.error(f"LangGraph工作流执行失败: {e}")
            # 回退到基础系统
            if hasattr(self, 'basic_system'):
                return self.basic_system.generate_ideas(research_interest)
            return []
    
    def get_workflow_visualization(self) -> str:
        """获取工作流可视化"""
        if not self.use_langgraph:
            return "LangGraph不可用，无法生成工作流可视化"
        
        try:
            # 尝试生成ASCII表示的工作流图
            return """
学术创意提案系统 - LangGraph工作流 (支持三种创意模式)

[开始] → [输入解析] → [主域搜索] → [跨域搜索] → [方法提取] → [创意组合] → [创意评估] → [结束]
   ↓         ↓           ↓           ↓           ↓           ↓           ↓
识别研究兴趣  解析领域    搜索热点    跨学科线索   提取候选    基于模式     质量评估
和推荐模式   和关键词    研究线索    和相关研究   方法/模型   生成创意     和排序

支持的创意模式：
1. Method Combination: 结合方法A和方法B
2. Problem Reframing: 重新定义问题并解决被忽视的挑战
3. Gap Filling: 识别并填补研究空白
4. New Benchmark: 提出新的评估基准或设置
"""
        except Exception as e:
            logger.error(f"生成工作流可视化失败: {e}")
            return "工作流可视化生成失败"
    
    def stream_workflow(self, research_interest: str):
        """流式执行工作流（适用于实时观察处理过程）"""
        if not self.use_langgraph:
            logger.warning("流式执行需要LangGraph支持")
            return self.generate_ideas(research_interest)
        
        try:
            # 初始化状态
            initial_state = {
                "research_interest": research_interest,
                "primary_domain": "",
                "related_domains": [],
                "suggested_patterns": [],
                "primary_threads": [],
                "interdisciplinary_threads": [],
                "candidate_methods": [],
                "idea_combinations": [],
                "final_ideas": [],
                "messages": [],
                "current_step": "initialized",
                "error_message": None
            }
            
            # 流式执行
            for step_output in self.compiled_graph.stream(initial_state):
                for node_name, node_output in step_output.items():
                    current_step = node_output.get("current_step", "unknown")
                    logger.info(f"完成步骤: {node_name} - {current_step}")
                    yield {
                        "node": node_name,
                        "step": current_step,
                        "output": node_output
                    }
                    
        except Exception as e:
            logger.error(f"流式工作流执行失败: {e}")
            yield {"error": str(e)}
    
    def get_system_info(self) -> Dict[str, Any]:
        """获取系统信息"""
        info = {
            "system_type": "LangGraph" if self.use_langgraph else "Basic",
            "langgraph_available": LANGGRAPH_AVAILABLE,
            "openai_configured": bool(self.openai_api_key),
            "version": "1.0.0"
        }
        
        if self.use_langgraph:
            info.update({
                "workflow_nodes": 6,  # 增加了方法提取节点
                "supports_streaming": True,
                "supports_visualization": True,
                "pattern_modes": ["method_combination", "problem_reframing", "gap_filling", "new_benchmark"],
                "arxiv_integration": hasattr(self.domain_searcher, 'use_real_search') and self.domain_searcher.use_real_search
            })
        
        return info


# 为向后兼容性提供的别名
AcademicIdeaSystemV2 = LangGraphAcademicSystem
