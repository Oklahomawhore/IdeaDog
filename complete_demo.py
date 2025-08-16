#!/usr/bin/env python3
"""
完整系统演示 - 包含PDF分析功能的学术创意提案系统
"""

import os
import sys
import logging
from pathlib import Path

# 添加项目根目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('system_demo.log')
    ]
)

logger = logging.getLogger(__name__)


def check_dependencies():
    """检查必要的依赖项"""
    print("检查系统依赖...")
    dependencies_ok = True
    
    # 检查OpenAI API密钥
    if not os.getenv("OPENAI_API_KEY"):
        print("✗ 未设置OPENAI_API_KEY环境变量")
        print("  请设置API密钥以启用完整功能")
        dependencies_ok = False
    else:
        print("✓ OpenAI API密钥已设置")
    
    # 检查核心依赖
    try:
        import langgraph
        print("✓ LangGraph已安装")
    except ImportError:
        print("✗ LangGraph未安装")
        dependencies_ok = False
    
    try:
        import arxiv
        print("✓ arXiv库已安装")
    except ImportError:
        print("✗ arXiv库未安装")
        dependencies_ok = False
    
    # 检查PDF分析依赖（可选）
    try:
        from nougat import NougatModel
        print("✓ Nougat已安装（PDF分析功能可用）")
    except ImportError:
        print("⚠ Nougat未安装（PDF分析功能不可用）")
        print("  可选：运行 'pip install nougat-ocr' 启用PDF深度分析")
    
    return dependencies_ok


def demo_basic_functionality():
    """演示基础功能"""
    print("\\n" + "="*60)
    print("基础功能演示")
    print("="*60)
    
    try:
        from langgraph_system import LangGraphAcademicSystem
        
        # 初始化系统
        system = LangGraphAcademicSystem()
        print("✓ 系统初始化成功")
        
        # 测试输入
        test_interest = "使用深度学习改进医学图像诊断的准确性"
        print(f"\\n测试输入: {test_interest}")
        
        # 生成创意
        result = system.generate_ideas(test_interest)
        
        print("\\n生成结果:")
        print(f"  主要领域: {result.get('primary_domain', 'N/A')}")
        print(f"  相关领域: {', '.join(result.get('related_domains', []))}")
        print(f"  推荐模式: {', '.join(result.get('suggested_patterns', []))}")
        print(f"  候选方法数量: {len(result.get('candidate_methods', []))}")
        print(f"  生成创意数量: {len(result.get('final_ideas', []))}")
        
        # 显示部分结果
        if result.get('final_ideas'):
            print("\\n生成的创意示例:")
            for i, idea in enumerate(result['final_ideas'][:2], 1):
                print(f"\\n创意 {i}:")
                print(f"  标题: {idea.get('title', 'N/A')}")
                print(f"  类型: {idea.get('pattern_type', 'N/A')}")
                if 'description' in idea:
                    desc = idea['description']
                    print(f"  描述: {desc[:150]}..." if len(desc) > 150 else f"  描述: {desc}")
                print(f"  可行性评分: {idea.get('feasibility_score', 'N/A')}")
                print(f"  创新性评分: {idea.get('novelty_score', 'N/A')}")
        
        return True
        
    except Exception as e:
        print(f"✗ 基础功能演示失败: {e}")
        logger.error(f"基础功能演示失败: {e}")
        return False


def demo_pdf_analysis_integration():
    """演示PDF分析集成"""
    print("\\n" + "="*60)
    print("PDF分析集成演示")
    print("="*60)
    
    try:
        from agents.pdf_analyzer import PDFAnalyzer
        
        # 检查PDF分析功能是否可用
        try:
            pdf_analyzer = PDFAnalyzer()
            print("✓ PDF分析器初始化成功")
        except Exception as e:
            print(f"⚠ PDF分析器初始化失败: {e}")
            print("  将使用基础文本分析功能")
            return True
        
        # 测试arXiv论文下载
        test_arxiv_id = "1706.03762"  # Attention Is All You Need
        print(f"\\n测试下载arXiv论文: {test_arxiv_id}")
        
        pdf_path = pdf_analyzer.download_arxiv_pdf(test_arxiv_id)
        if pdf_path:
            print(f"✓ PDF下载成功: {pdf_path.name}")
            
            # 测试PDF分析
            print("\\n正在进行PDF分析...")
            analysis = pdf_analyzer.analyze_pdf_with_nougat(pdf_path)
            
            if analysis:
                print("✓ PDF分析成功")
                print(f"  提取章节: {len(analysis.get('sections', []))}")
                print(f"  识别方程式: {len(analysis.get('equations', []))}")
                print(f"  关键概念: {len(analysis.get('key_concepts', []))}")
                print(f"  方法论: {len(analysis.get('methodologies', []))}")
                
                # 显示部分分析结果
                if analysis.get('key_concepts'):
                    print(f"\\n关键概念示例: {', '.join(analysis['key_concepts'][:5])}")
                
                if analysis.get('methodologies'):
                    print(f"\\n方法论示例:")
                    for i, method in enumerate(analysis['methodologies'][:2], 1):
                        print(f"  {i}. {method}")
            else:
                print("⚠ PDF分析未返回结果（可能需要Nougat）")
        else:
            print("✗ PDF下载失败")
        
        # 清理资源
        pdf_analyzer.cleanup()
        print("✓ 临时文件清理完成")
        
        return True
        
    except Exception as e:
        print(f"✗ PDF分析集成演示失败: {e}")
        logger.error(f"PDF分析集成演示失败: {e}")
        return False


def demo_pattern_based_generation():
    """演示基于模式的创意生成"""
    print("\\n" + "="*60)
    print("基于模式的创意生成演示")
    print("="*60)
    
    try:
        from models.idea_patterns import IdeaPatternMatcher, IdeaPatternType
        from agents.advanced_idea_combiner import AdvancedIdeaCombinerAgent
        
        # 初始化模式匹配器
        pattern_matcher = IdeaPatternMatcher()
        
        # 测试模式推荐
        test_interests = [
            "使用强化学习优化自动驾驶",
            "结合图神经网络和注意力机制",
            "解决深度学习的计算瓶颈问题"
        ]
        
        for interest in test_interests:
            print(f"\\n测试输入: {interest}")
            patterns = pattern_matcher.suggest_pattern_for_interest(interest)
            print(f"推荐模式: {[p.value for p in patterns]}")
        
        # 测试高级创意组合器
        print("\\n测试高级创意组合器...")
        combiner = AdvancedIdeaCombinerAgent()
        
        # 模拟状态
        mock_state = {
            "research_interest": "改进机器学习模型的可解释性",
            "primary_domain": "机器学习",
            "related_domains": ["认知科学", "可视化"],
            "suggested_patterns": ["Domain-adaptation", "Hybridization"],
            "candidate_methods": [
                {
                    "name": "LIME解释方法",
                    "description": "局部可解释性方法",
                    "domain": "机器学习",
                    "strengths": ["直观易懂", "模型无关"],
                    "weaknesses": ["局部性限制", "计算开销"]
                },
                {
                    "name": "注意力可视化",
                    "description": "神经网络注意力机制可视化",
                    "domain": "深度学习",
                    "strengths": ["直观展示", "实时性"],
                    "weaknesses": ["复杂模型限制", "解释深度有限"]
                }
            ]
        }
        
        result = combiner.combine_ideas_with_patterns(mock_state)
        
        if result.get("final_ideas"):
            print(f"\\n生成了 {len(result['final_ideas'])} 个基于模式的创意:")
            for i, idea in enumerate(result['final_ideas'][:2], 1):
                print(f"\\n创意 {i}:")
                print(f"  标题: {idea.get('title', 'N/A')}")
                print(f"  模式: {idea.get('pattern_type', 'N/A')}")
                print(f"  描述: {idea.get('description', 'N/A')[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"✗ 模式生成演示失败: {e}")
        logger.error(f"模式生成演示失败: {e}")
        return False


def interactive_demo():
    """交互式演示"""
    print("\\n" + "="*60)
    print("交互式演示")
    print("="*60)
    
    try:
        from langgraph_system import LangGraphAcademicSystem
        
        system = LangGraphAcademicSystem()
        print("✓ 系统准备就绪")
        
        print("\\n请输入您的研究兴趣（输入'quit'退出）:")
        
        while True:
            user_input = input("\\n> ").strip()
            
            if user_input.lower() in ['quit', 'exit', '退出']:
                print("退出交互模式")
                break
            
            if not user_input:
                print("请输入有效的研究兴趣")
                continue
            
            try:
                print(f"\\n正在为 '{user_input}' 生成创意...")
                result = system.generate_ideas(user_input)
                
                print("\\n=== 生成结果 ===")
                print(f"主要领域: {result.get('primary_domain', 'N/A')}")
                print(f"相关领域: {', '.join(result.get('related_domains', []))}")
                print(f"推荐模式: {', '.join(result.get('suggested_patterns', []))}")
                
                if result.get('final_ideas'):
                    print(f"\\n生成了 {len(result['final_ideas'])} 个创意:")
                    for i, idea in enumerate(result['final_ideas'][:3], 1):
                        print(f"\\n{i}. {idea.get('title', 'N/A')}")
                        print(f"   类型: {idea.get('pattern_type', 'N/A')}")
                        print(f"   可行性: {idea.get('feasibility_score', 'N/A')}")
                        print(f"   创新性: {idea.get('novelty_score', 'N/A')}")
                else:
                    print("\\n未生成创意，请尝试其他输入")
                
            except Exception as e:
                print(f"\\n生成失败: {e}")
                logger.error(f"交互生成失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"✗ 交互式演示失败: {e}")
        logger.error(f"交互式演示失败: {e}")
        return False


def main():
    """主函数"""
    print("学术创意提案系统 - 完整演示")
    print("集成PDF深度分析、多模式创意生成")
    print("="*60)
    
    # 检查依赖
    if not check_dependencies():
        print("\\n⚠ 部分依赖项缺失，功能可能受限")
        response = input("是否继续演示？(y/n): ").strip().lower()
        if response not in ['y', 'yes', '是']:
            print("演示已取消")
            return
    
    demo_success = 0
    total_demos = 4
    
    # 运行各种演示
    if demo_basic_functionality():
        demo_success += 1
    
    if demo_pdf_analysis_integration():
        demo_success += 1
    
    if demo_pattern_based_generation():
        demo_success += 1
    
    # 交互式演示（可选）
    print("\\n是否运行交互式演示？")
    response = input("输入 'y' 开始交互模式，或按Enter跳过: ").strip().lower()
    if response in ['y', 'yes', '是']:
        if interactive_demo():
            demo_success += 1
    else:
        print("跳过交互式演示")
        total_demos = 3
    
    # 总结
    print("\\n" + "="*60)
    print("演示完成总结")
    print("="*60)
    print(f"成功演示: {demo_success}/{total_demos}")
    
    if demo_success == total_demos:
        print("✓ 所有演示成功完成")
        print("系统功能正常，可以开始使用")
    elif demo_success > 0:
        print("⚠ 部分演示成功")
        print("系统基本功能可用，建议检查依赖项")
    else:
        print("✗ 演示失败")
        print("请检查依赖项和配置")
    
    print("\\n感谢使用学术创意提案系统！")


if __name__ == "__main__":
    main()
