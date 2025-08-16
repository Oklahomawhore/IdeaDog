#!/usr/bin/env python3
"""
演示新的三种创意模式和arXiv集成功能
"""

import os
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from langgraph_system import LangGraphAcademicSystem
from models.idea_patterns import IdeaPatternType, IdeaPatternMatcher
from agents.input_parser import InputParserAgent

def test_llm_domain_analysis():
    """测试LLM驱动的领域分析"""
    print("\n" + "=" * 60)
    print("测试LLM驱动的领域分析")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    if not parser.use_llm:
        print("⚠ LLM不可用，跳过此测试")
        return
    
    test_interest = "开发基于深度学习的智能医疗诊断系统"
    print(f"研究兴趣: {test_interest}")
    
    try:
        # 详细分析
        analysis = parser.get_detailed_domain_analysis(test_interest)
        
        print(f"\n✓ 领域分析结果:")
        print(f"主要领域: {analysis['primary_domain']}")
        
        print(f"\n相关领域详细信息:")
        for i, domain_info in enumerate(analysis['related_domains'][:3], 1):
            domain_name = domain_info.get('domain', 'Unknown')
            score = domain_info.get('connectivity_score', 0)
            connection_type = domain_info.get('connection_type', 'N/A')
            
            print(f"  {i}. {domain_name} (连接性: {score:.2f})")
            print(f"     连接类型: {connection_type}")
            
            opportunities = domain_info.get('innovation_opportunities', '')
            if opportunities:
                print(f"     创新机会: {opportunities}")
        
        # 搜索策略建议
        strategies = parser.suggest_search_strategies(test_interest, analysis)
        print(f"\n搜索策略建议:")
        
        for strategy in strategies.get('search_strategies', [])[:2]:
            pattern_type = strategy.get('pattern_type', 'Unknown')
            recommended_domains = strategy.get('recommended_domains', [])
            search_focus = strategy.get('search_focus', '')
            
            print(f"  • {pattern_type}模式:")
            print(f"    推荐领域: {', '.join(recommended_domains)}")
            print(f"    搜索重点: {search_focus}")
    
    except Exception as e:
        print(f"LLM分析失败: {e}")

def test_pattern_matching():
    """测试创意模式匹配"""
    print("=" * 60)
    print("测试创意模式匹配")
    print("=" * 60)
    
    matcher = IdeaPatternMatcher()
    
    test_interests = [
        "将深度学习应用到医疗诊断",
        "结合计算机视觉和自然语言处理",
        "改进现有的Transformer模型性能",
        "研究量子计算在机器学习中的应用"
    ]
    
    for interest in test_interests:
        patterns = matcher.suggest_pattern_for_interest(interest)
        print(f"\n研究兴趣: {interest}")
        print(f"推荐模式: {[p.value for p in patterns]}")

def test_arxiv_search():
    """测试arXiv搜索功能"""
    print("\n" + "=" * 60)
    print("测试arXiv搜索功能")
    print("=" * 60)
    
    # 检查是否有API密钥
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("警告: 未设置OPENAI_API_KEY，将使用模拟搜索")
    
    system = LangGraphAcademicSystem(openai_api_key=api_key)
    
    # 测试搜索功能
    from agents.domain_searcher import DomainSearcherAgent
    searcher = DomainSearcherAgent(openai_api_key=api_key)
    
    if hasattr(searcher, 'use_real_search') and searcher.use_real_search:
        print("✓ 已启用真实arXiv搜索")
        
        # 测试搜索查询生成
        test_domain = "计算机科学"
        test_interest = "大规模语言模型在科学发现中的应用"
        
        print(f"\n测试查询生成:")
        print(f"领域: {test_domain}")
        print(f"兴趣: {test_interest}")
        
        try:
            queries = searcher._generate_search_queries(test_domain, test_interest)
            print(f"生成的查询: {queries}")
        except Exception as e:
            print(f"查询生成失败: {e}")
    else:
        print("⚠ 使用模拟搜索")

def test_full_workflow():
    """测试完整的工作流"""
    print("\n" + "=" * 60)
    print("测试完整工作流")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    system = LangGraphAcademicSystem(openai_api_key=api_key)
    
    # 显示系统信息
    info = system.get_system_info()
    print(f"系统信息:")
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    # 显示工作流可视化
    print("\n工作流图:")
    print(system.get_workflow_visualization())
    
    # 测试创意生成
    test_interest = "将大规模语言模型应用于生物学研究"
    print(f"\n测试创意生成: {test_interest}")
    
    try:
        ideas = system.generate_ideas(test_interest)
        print(f"\n生成了 {len(ideas)} 个创意:")
        
        for i, idea in enumerate(ideas[:3], 1):  # 只显示前3个
            print(f"\n--- 创意 {i} ---")
            print(f"标题: {idea.title}")
            print(f"描述: {idea.description[:200]}...")
            print(f"评分: 新颖性={idea.novelty_score:.2f}, 可行性={idea.feasibility_score:.2f}, 影响力={idea.impact_potential:.2f}")
    
    except Exception as e:
        print(f"创意生成失败: {e}")

def test_streaming_workflow():
    """测试流式工作流"""
    print("\n" + "=" * 60)
    print("测试流式工作流")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    system = LangGraphAcademicSystem(openai_api_key=api_key)
    
    if not system.use_langgraph:
        print("LangGraph不可用，跳过流式测试")
        return
    
    test_interest = "量子机器学习算法优化"
    print(f"流式处理: {test_interest}")
    
    try:
        for step in system.stream_workflow(test_interest):
            if "error" in step:
                print(f"错误: {step['error']}")
                break
            else:
                node = step.get("node", "unknown")
                current_step = step.get("step", "unknown")
                print(f"  ✓ 完成节点: {node} - {current_step}")
    
    except Exception as e:
        print(f"流式工作流失败: {e}")

def main():
    """主函数"""
    print("学术创意提案系统 - 新功能演示")
    print("支持三种创意模式 + arXiv集成")
    
    # 运行所有测试
    test_llm_domain_analysis()
    test_pattern_matching()
    test_arxiv_search()
    test_full_workflow()
    test_streaming_workflow()
    
    print("\n" + "=" * 60)
    print("演示完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
