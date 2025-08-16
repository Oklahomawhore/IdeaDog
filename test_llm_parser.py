#!/usr/bin/env python3
"""
演示LLM驱动的领域识别和分析功能
"""

import os
import json
import logging
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from agents.input_parser import InputParserAgent

def test_basic_domain_identification():
    """测试基本的领域识别功能"""
    print("=" * 60)
    print("测试基本领域识别功能")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    test_cases = [
        "使用深度学习技术改进医疗影像诊断的准确性",
        "将自然语言处理应用于法律文档分析",
        "结合量子计算和机器学习优化金融投资组合",
        "研究气候变化对生态系统的影响并提出保护策略",
        "开发新型纳米材料用于能源存储设备"
    ]
    
    for i, research_interest in enumerate(test_cases, 1):
        print(f"\n--- 测试案例 {i} ---")
        print(f"研究兴趣: {research_interest}")
        
        if parser.use_llm:
            # 使用LLM识别
            primary_domain = parser._identify_primary_domain_with_llm(research_interest)
            related_domains = parser._identify_related_domains_with_llm(research_interest, primary_domain)
            
            print(f"✓ LLM识别结果:")
            print(f"  主要领域: {primary_domain}")
            print(f"  相关领域: {related_domains}")
        else:
            print("⚠ LLM不可用，使用基于规则的方法")
            primary_domain = parser._identify_primary_domain_rule_based(research_interest.lower())
            related_domains = parser._identify_related_domains_rule_based(research_interest.lower(), primary_domain)
            
            print(f"规则方法结果:")
            print(f"  主要领域: {primary_domain}")
            print(f"  相关领域: {related_domains}")

def test_detailed_domain_analysis():
    """测试详细的领域分析功能"""
    print("\n" + "=" * 60)
    print("测试详细领域分析功能")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    if not parser.use_llm:
        print("⚠ 详细分析需要LLM支持，跳过此测试")
        return
    
    research_interest = "开发基于人工智能的个性化医疗诊断系统"
    print(f"研究兴趣: {research_interest}")
    
    try:
        analysis = parser.get_detailed_domain_analysis(research_interest)
        
        print(f"\n✓ 详细分析结果:")
        print(f"主要领域: {analysis['primary_domain']}")
        
        print(f"\n相关领域详细分析:")
        for i, domain_info in enumerate(analysis['related_domains'][:3], 1):
            print(f"\n  {i}. {domain_info.get('domain', 'Unknown')}")
            print(f"     连接性评分: {domain_info.get('connectivity_score', 0)}")
            print(f"     连接类型: {domain_info.get('connection_type', 'N/A')}")
            print(f"     合作潜力: {domain_info.get('collaboration_potential', 'N/A')}")
            
            intersections = domain_info.get('specific_intersections', [])
            if intersections:
                print(f"     具体交叉点: {', '.join(intersections[:3])}")
    
    except Exception as e:
        print(f"详细分析失败: {e}")

def test_search_strategy_generation():
    """测试搜索策略生成功能"""
    print("\n" + "=" * 60)
    print("测试搜索策略生成功能")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    if not parser.use_llm:
        print("⚠ 搜索策略生成需要LLM支持，跳过此测试")
        return
    
    research_interest = "将区块链技术应用于供应链管理和可持续发展"
    print(f"研究兴趣: {research_interest}")
    
    try:
        # 首先获取领域分析
        domain_analysis = parser.get_detailed_domain_analysis(research_interest)
        
        # 生成搜索策略
        strategies = parser.suggest_search_strategies(research_interest, domain_analysis)
        
        print(f"\n✓ 搜索策略建议:")
        
        search_strategies = strategies.get('search_strategies', [])
        for i, strategy in enumerate(search_strategies[:3], 1):
            print(f"\n  策略 {i}: {strategy.get('pattern_type', 'Unknown')}")
            print(f"    推荐搜索领域: {strategy.get('recommended_domains', [])}")
            print(f"    搜索重点: {strategy.get('search_focus', 'N/A')}")
            print(f"    关键方法论: {strategy.get('key_methodologies', [])}")
            print(f"    搜索关键词: {strategy.get('search_keywords', [])}")
        
        priority_combinations = strategies.get('priority_combinations', [])
        if priority_combinations:
            print(f"\n  优先组合建议:")
            for combo in priority_combinations[:2]:
                domain_pair = combo.get('domain_pair', [])
                synergy_score = combo.get('synergy_score', 0)
                innovation_potential = combo.get('innovation_potential', 'N/A')
                
                print(f"    {' + '.join(domain_pair)} (协同评分: {synergy_score})")
                print(f"      创新潜力: {innovation_potential}")
    
    except Exception as e:
        print(f"搜索策略生成失败: {e}")

def test_comparison_with_rule_based():
    """比较LLM方法与基于规则方法的差异"""
    print("\n" + "=" * 60)
    print("LLM方法 vs 基于规则方法比较")
    print("=" * 60)
    
    api_key = os.getenv("OPENAI_API_KEY")
    parser = InputParserAgent(openai_api_key=api_key)
    
    test_case = "使用机器学习算法预测股票市场趋势并优化投资策略"
    print(f"测试案例: {test_case}")
    
    # 基于规则的方法
    print(f"\n📋 基于规则的方法:")
    rule_primary = parser._identify_primary_domain_rule_based(test_case.lower())
    rule_related = parser._identify_related_domains_rule_based(test_case.lower(), rule_primary)
    print(f"  主要领域: {rule_primary}")
    print(f"  相关领域: {rule_related}")
    
    # LLM方法
    if parser.use_llm:
        print(f"\n🤖 LLM驱动的方法:")
        try:
            llm_primary = parser._identify_primary_domain_with_llm(test_case)
            llm_related = parser._identify_related_domains_with_llm(test_case, llm_primary)
            print(f"  主要领域: {llm_primary}")
            print(f"  相关领域: {llm_related}")
            
            # 分析差异
            print(f"\n🔍 方法差异分析:")
            print(f"  主要领域是否一致: {'✓' if rule_primary == llm_primary else '✗'}")
            
            common_domains = set(rule_related) & set(llm_related)
            print(f"  相关领域重叠: {list(common_domains)}")
            print(f"  规则独有: {list(set(rule_related) - set(llm_related))}")
            print(f"  LLM独有: {list(set(llm_related) - set(rule_related))}")
            
        except Exception as e:
            print(f"  LLM方法失败: {e}")
    else:
        print(f"\n⚠ LLM不可用，无法进行比较")

def main():
    """主函数"""
    print("LLM驱动的领域识别和分析功能演示")
    
    # 检查API密钥
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        print(f"✓ 已配置OpenAI API密钥")
    else:
        print(f"⚠ 未配置OpenAI API密钥，将使用基于规则的方法")
    
    # 运行所有测试
    test_basic_domain_identification()
    test_detailed_domain_analysis()
    test_search_strategy_generation()
    test_comparison_with_rule_based()
    
    print("\n" + "=" * 60)
    print("演示完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
