#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学术创意提案系统 - 主程序入口
Academic Idea Proposal System - Main Entry Point
"""

import os
import sys
import argparse
import logging
from typing import List

# 尝试导入LangGraph版本的系统
try:
    from langgraph_system import LangGraphAcademicSystem as AcademicIdeaSystem
    LANGGRAPH_SYSTEM_AVAILABLE = True
except ImportError:
    # 回退到基础版本
    from academic_idea_system import AcademicIdeaSystem
    LANGGRAPH_SYSTEM_AVAILABLE = False

from models.idea import ResearchIdea

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('idea_system.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='学术创意提案系统')
    parser.add_argument(
        '--interest', 
        type=str, 
        help='研究兴趣描述',
        default=None
    )
    parser.add_argument(
        '--interactive', 
        action='store_true',
        help='启用交互模式'
    )
    parser.add_argument(
        '--export', 
        type=str,
        help='导出结果到文件',
        default=None
    )
    parser.add_argument(
        '--verbose', 
        action='store_true',
        help='详细输出模式'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # 初始化系统
    system_type = "LangGraph" if LANGGRAPH_SYSTEM_AVAILABLE else "基础版本"
    print(f"🚀 启动学术创意提案系统 ({system_type})...")
    system = AcademicIdeaSystem()
    
    if args.interactive or args.interest is None:
        # 交互模式
        run_interactive_mode(system, args.export)
    else:
        # 命令行模式
        run_command_mode(system, args.interest, args.export)


def run_interactive_mode(system: AcademicIdeaSystem, export_file: str = None):
    """运行交互模式"""
    print("\n" + "="*60)
    print(f"🎓 欢迎使用学术创意提案系统 (交互模式)")
    if LANGGRAPH_SYSTEM_AVAILABLE:
        print("✨ 当前使用 LangGraph 多代理工作流版本")
    else:
        print("📝 当前使用基础版本 (建议安装LangGraph获得更好体验)")
    print("="*60)
    print("本系统将帮助您生成A+B类型的跨学科研究创意")
    print("请输入您感兴趣的研究领域，系统将自动搜索相关研究线索并生成创新创意。")
    print("\n提示：您可以输入 'quit' 或 'exit' 退出系统")
    print("-"*60)
    
    while True:
        try:
            # 获取用户输入
            research_interest = input("\n💡 请描述您的研究兴趣: ").strip()
            
            if not research_interest:
                print("❌ 请输入有效的研究兴趣描述")
                continue
                
            if research_interest.lower() in ['quit', 'exit', '退出', 'q']:
                print("👋 感谢使用学术创意提案系统，再见！")
                break
            
            # 生成创意
            print(f"\n🔍 正在为「{research_interest}」生成创意...")
            print("⏳ 这可能需要几秒钟时间，请稍候...")
            
            ideas = system.generate_ideas(research_interest)
            
            if ideas:
                system.print_ideas_summary(ideas)
                
                # 询问是否导出
                if export_file or input("\n📁 是否导出结果到文件? (y/N): ").lower().startswith('y'):
                    filename = export_file or f"research_ideas_{research_interest[:10]}.txt"
                    if system.export_ideas_to_file(ideas, filename):
                        print(f"✅ 结果已导出到: {filename}")
                    else:
                        print("❌ 导出失败")
                        
                # 询问是否继续
                if not input("\n🔄 是否继续生成其他创意? (Y/n): ").lower().startswith('n'):
                    continue
                else:
                    break
            else:
                print("❌ 未能生成创意，请尝试其他研究兴趣描述")
                
        except KeyboardInterrupt:
            print("\n\n👋 用户中断，退出系统")
            break
        except Exception as e:
            logger.error(f"运行时错误: {e}")
            print(f"❌ 发生错误: {e}")
            print("🔧 请检查输入或联系系统管理员")


def run_command_mode(system: AcademicIdeaSystem, research_interest: str, export_file: str = None):
    """运行命令行模式"""
    print(f"\n🔍 正在为「{research_interest}」生成创意...")
    
    try:
        ideas = system.generate_ideas(research_interest)
        
        if ideas:
            system.print_ideas_summary(ideas)
            
            if export_file:
                if system.export_ideas_to_file(ideas, export_file):
                    print(f"\n✅ 结果已导出到: {export_file}")
                else:
                    print("\n❌ 导出失败")
        else:
            print("❌ 未能生成创意，请尝试其他研究兴趣描述")
            
    except Exception as e:
        logger.error(f"命令行模式错误: {e}")
        print(f"❌ 发生错误: {e}")
        sys.exit(1)


def demo_examples():
    """演示示例"""
    examples = [
        "机器学习在医疗诊断中的应用",
        "量子计算与密码学的结合",
        "生物材料在组织工程中的应用",
        "人工智能在环境监测中的作用",
        "区块链技术在供应链管理中的应用"
    ]
    
    print("\n" + "="*60)
    print("🎯 演示示例")
    print("="*60)
    
    system = AcademicIdeaSystem()
    
    for i, example in enumerate(examples[:2], 1):  # 只演示前两个
        print(f"\n📋 示例 {i}: {example}")
        print("-" * 40)
        
        ideas = system.generate_ideas(example)
        if ideas:
            # 只显示前两个创意的简要信息
            for j, idea in enumerate(ideas[:2], 1):
                print(f"  💡 创意{j}: {idea.title}")
                print(f"     领域: {' × '.join(idea.combined_fields)}")
                print(f"     评分: 新颖性{idea.novelty_score:.2f} | 可行性{idea.feasibility_score:.2f}")
        print()


if __name__ == "__main__":
    try:
        # 检查是否有命令行参数
        if len(sys.argv) == 1:
            # 没有参数时，显示帮助信息并运行演示
            print("🎓 学术创意提案系统")
            print("\n使用方法:")
            print("  python main.py --interest '您的研究兴趣'")
            print("  python main.py --interactive")
            print("  python main.py --help")
            
            if input("\n🎯 是否运行演示示例? (Y/n): ").lower().startswith('n'):
                print("💡 提示: 使用 --interactive 参数启动交互模式")
            else:
                demo_examples()
        else:
            main()
            
    except Exception as e:
        logger.error(f"程序启动错误: {e}")
        print(f"❌ 程序启动失败: {e}")
        sys.exit(1)
