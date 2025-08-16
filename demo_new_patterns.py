#!/usr/bin/env python3
"""
演示新的四种创意模式功能
1. Method Combination (方法组合)
2. Problem Reframing (问题重构) 
3. Gap Filling (空白填补)
4. New Benchmark (新基准)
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

def test_new_pattern_matching():
    """测试新的创意模式匹配"""
    print("\n" + "=" * 60)
    print("测试新的四种创意模式匹配")
    print("=" * 60)
    
    matcher = IdeaPatternMatcher()
    
    test_interests = [
        "结合Transformer和CNN进行图像识别",
        "重新思考目标检测中的假设问题", 
        "填补多模态学习在医疗领域的空白",
        "为机器学习模型建立新的鲁棒性评估基准",
        "将深度学习应用到量子计算",
        "改进现有的自然语言处理方法"
    ]
    
    for interest in test_interests:
        patterns = matcher.suggest_pattern_for_interest(interest)
        print(f"\n研究兴趣: {interest}")
        print(f"推荐模式: {[p.value for p in patterns]}")

def test_pattern_specific_generation():
    """测试特定模式的创意生成"""
    print("\n" + "=" * 60)
    print("测试四种模式的创意生成")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    system = LangGraphAcademicSystem(openai_api_key=api_key)
    
    test_cases = [
        {
            "interest": "结合CNN和Transformer处理视频数据",
            "expected_pattern": "Method Combination"
        },
        {
            "interest": "重新定义机器学习中的公平性问题",
            "expected_pattern": "Problem Reframing"
        },
        {
            "interest": "研究小样本学习在医疗诊断中的应用空白",
            "expected_pattern": "Gap Filling"
        },
        {
            "interest": "建立更好的对话系统评估标准",
            "expected_pattern": "New Benchmark"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        interest = test_case["interest"]
        expected = test_case["expected_pattern"]
        
        print(f"\n--- 测试案例 {i}: {expected} ---")
        print(f"研究兴趣: {interest}")
        
        try:
            ideas = system.generate_ideas(interest)
            
            if ideas:
                print(f"✓ 成功生成 {len(ideas)} 个创意")
                
                # 检查是否生成了预期模式的创意
                pattern_found = False
                for idea in ideas:
                    if hasattr(idea, 'pattern_type') and expected.lower().replace(' ', '_') in idea.pattern_type.lower():
                        pattern_found = True
                        break
                
                if pattern_found:
                    print(f"✓ 成功生成预期模式 ({expected}) 的创意")
                else:
                    print(f"⚠ 未找到预期模式 ({expected}) 的创意")
                
                # 显示第一个创意的详情
                first_idea = ideas[0]
                print(f"\n首个创意示例:")
                print(f"  标题: {getattr(first_idea, 'title', 'N/A')}")
                if hasattr(first_idea, 'pattern_type'):
                    print(f"  模式: {first_idea.pattern_type}")
                if hasattr(first_idea, 'description'):
                    desc = first_idea.description
                    print(f"  描述: {desc[:100]}..." if len(desc) > 100 else f"  描述: {desc}")
                
            else:
                print("✗ 未生成任何创意")
                
        except Exception as e:
            print(f"✗ 创意生成失败: {e}")

def test_llm_pattern_analysis():
    """测试LLM驱动的模式分析"""
    print("\n" + "=" * 60)
    print("测试LLM驱动的模式推荐")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    if not parser.use_llm:
        print("⚠ LLM不可用，跳过此测试")
        return
    
    test_interests = [
        "开发结合多种深度学习架构的新方法",
        "质疑现有推荐系统的评估假设",
        "寻找计算机视觉在农业中的未开发应用",
        "创建更真实的强化学习测试环境"
    ]
    
    for interest in test_interests:
        print(f"\n研究兴趣: {interest}")
        
        try:
            # 获取详细领域分析
            analysis = parser.get_detailed_domain_analysis(interest)
            
            # 获取搜索策略建议
            strategies = parser.suggest_search_strategies(interest, analysis)
            
            search_strategies = strategies.get('search_strategies', [])
            if search_strategies:
                print(f"LLM推荐的搜索策略:")
                for strategy in search_strategies[:2]:  # 显示前两个策略
                    pattern_type = strategy.get('pattern_type', 'Unknown')
                    search_focus = strategy.get('search_focus', 'N/A')
                    print(f"  • {pattern_type}: {search_focus}")
            else:
                print("  未获得搜索策略建议")
                
        except Exception as e:
            print(f"  分析失败: {e}")

def test_full_workflow_with_new_patterns():
    """测试使用新模式的完整工作流"""
    print("\n" + "=" * 60)
    print("测试新模式的完整工作流")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    system = LangGraphAcademicSystem(openai_api_key=api_key)
    
    # 显示系统信息
    info = system.get_system_info()
    print(f"系统信息:")
    for key, value in info.items():
        print(f"  {key}: {value}")
    
    # 测试多种输入类型
    test_inputs = [
        "结合BERT和CNN做文本分类",  # Method Combination
        "重新审视对话系统的评估方法",  # Problem Reframing
        "探索区块链在医疗数据管理中的潜力",  # Gap Filling
        "设计更好的图像生成质量评估标准"  # New Benchmark
    ]
    
    for i, test_input in enumerate(test_inputs, 1):
        print(f"\n=== 测试 {i}: {test_input} ===")
        
        try:
            if system.use_langgraph:
                # 使用流式处理观察工作流
                print("流式处理过程:")
                for step in system.stream_workflow(test_input):
                    if "error" in step:
                        print(f"  ✗ 错误: {step['error']}")
                        break
                    else:
                        node = step.get("node", "unknown")
                        current_step = step.get("step", "unknown")
                        print(f"  ✓ {node}: {current_step}")
            else:
                # 直接生成创意
                ideas = system.generate_ideas(test_input)
                print(f"✓ 生成了 {len(ideas)} 个创意")
                
                if ideas:
                    # 按模式分组显示
                    pattern_groups = {}
                    for idea in ideas:
                        pattern = getattr(idea, 'pattern_type', 'unknown')
                        if pattern not in pattern_groups:
                            pattern_groups[pattern] = []
                        pattern_groups[pattern].append(idea)
                    
                    print(f"创意模式分布:")
                    for pattern, pattern_ideas in pattern_groups.items():
                        print(f"  {pattern}: {len(pattern_ideas)} 个创意")
                        
        except Exception as e:
            print(f"  ✗ 测试失败: {e}")

def main():
    """主函数"""
    print("学术创意提案系统 - 新四种模式演示")
    print("=" * 60)
    
    # 检查环境
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print("✓ OpenAI API密钥已配置")
    else:
        print("⚠ 未配置OpenAI API密钥，部分功能将受限")
    
    # 运行所有测试
    test_new_pattern_matching()
    test_pattern_specific_generation()
    test_llm_pattern_analysis() 
    test_full_workflow_with_new_patterns()
    
    print("\n" + "=" * 60)
    print("新模式演示完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
