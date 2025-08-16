#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学术创意提案系统演示脚本
Academic Idea Proposal System Demo
"""

import sys
import time
from typing import List

# 添加项目根目录到路径
sys.path.append('.')

try:
    from langgraph_system import LangGraphAcademicSystem
    LANGGRAPH_AVAILABLE = True
except ImportError:
    LANGGRAPH_AVAILABLE = False

from academic_idea_system import AcademicIdeaSystem
from models.idea import ResearchIdea


class DemoRunner:
    """演示运行器"""
    
    def __init__(self):
        self.demo_interests = [
            "机器学习在医疗诊断中的应用",
            "量子计算与密码学的结合研究",
            "人工智能在环境保护中的作用",
            "生物材料在组织工程中的创新应用",
            "区块链技术在供应链管理中的应用"
        ]
    
    def run_full_demo(self):
        """运行完整演示"""
        self.print_header()
        
        # 检查系统可用性
        if LANGGRAPH_AVAILABLE:
            print("✅ LangGraph多代理系统可用")
            system = LangGraphAcademicSystem()
        else:
            print("📝 使用基础版本系统")
            system = AcademicIdeaSystem()
        
        # 显示系统信息
        if hasattr(system, 'get_system_info'):
            info = system.get_system_info()
            self.print_system_info(info)
        
        # 运行演示示例
        self.run_demo_examples(system)
        
        # 如果是LangGraph系统，显示工作流可视化
        if hasattr(system, 'get_workflow_visualization'):
            self.print_workflow_visualization(system)
    
    def print_header(self):
        """打印演示头部"""
        print("=" * 80)
        print("🎓 学术创意提案系统 - 完整演示")
        print("=" * 80)
        print("📋 本演示将展示系统如何生成A+B类型的跨学科研究创意")
        print("🔬 系统特点：")
        print("   • 多代理并行搜索不同研究领域")
        print("   • 智能结合跨学科研究想法")
        print("   • 生成创新的A+B类型研究提案")
        print("   • 自动评估创意质量和可行性")
        print("-" * 80)
    
    def print_system_info(self, info: dict):
        """打印系统信息"""
        print(f"\n🔧 系统信息:")
        print(f"   系统类型: {info.get('system_type', '未知')}")
        print(f"   LangGraph可用: {'是' if info.get('langgraph_available') else '否'}")
        print(f"   OpenAI配置: {'是' if info.get('openai_configured') else '否'}")
        print(f"   版本: {info.get('version', '未知')}")
        
        if info.get('supports_streaming'):
            print(f"   支持流式处理: 是")
        if info.get('supports_visualization'):
            print(f"   支持工作流可视化: 是")
        print()
    
    def run_demo_examples(self, system):
        """运行演示示例"""
        print(f"\n🚀 开始演示 - 将处理 {len(self.demo_interests)} 个研究兴趣示例")
        print("=" * 80)
        
        for i, interest in enumerate(self.demo_interests, 1):
            print(f"\n📖 示例 {i}: {interest}")
            print("-" * 60)
            
            # 显示处理进度
            print("⏳ 正在生成创意...")
            
            try:
                # 生成创意
                start_time = time.time()
                ideas = system.generate_ideas(interest)
                end_time = time.time()
                
                processing_time = end_time - start_time
                print(f"✅ 处理完成 (耗时: {processing_time:.2f}秒)")
                
                if ideas:
                    self.display_ideas_summary(ideas[:3])  # 只显示前3个
                else:
                    print("❌ 未能生成创意")
                    
            except Exception as e:
                print(f"❌ 处理失败: {e}")
            
            # 添加分隔符，除了最后一个示例
            if i < len(self.demo_interests):
                print("\n" + "🔄" * 20)
                time.sleep(1)  # 短暂暂停以便观察
    
    def display_ideas_summary(self, ideas: List[ResearchIdea]):
        """显示创意摘要"""
        print(f"\n💡 生成了 {len(ideas)} 个优质创意:")
        
        for i, idea in enumerate(ideas, 1):
            print(f"\n  【创意 {i}】 {idea.title}")
            print(f"    🔬 研究领域: {' × '.join(idea.combined_fields)}")
            
            # 简化描述显示
            description = idea.description
            if len(description) > 100:
                description = description[:100] + "..."
            print(f"    📝 描述: {description}")
            
            # 评分信息
            print(f"    📊 评分: 新颖性{idea.novelty_score:.2f} | "
                  f"可行性{idea.feasibility_score:.2f} | "
                  f"影响潜力{idea.impact_potential:.2f}")
    
    def print_workflow_visualization(self, system):
        """打印工作流可视化"""
        try:
            visualization = system.get_workflow_visualization()
            print("\n" + "="*80)
            print("🔄 LangGraph 工作流可视化")
            print("="*80)
            print(visualization)
        except Exception as e:
            print(f"工作流可视化获取失败: {e}")
    
    def run_interactive_demo(self):
        """运行交互式演示"""
        print("🎮 交互式演示模式")
        print("您可以输入自己的研究兴趣，系统将实时生成创意")
        print("输入 'quit' 退出演示")
        print("-" * 60)
        
        # 初始化系统
        if LANGGRAPH_AVAILABLE:
            system = LangGraphAcademicSystem()
        else:
            system = AcademicIdeaSystem()
        
        while True:
            try:
                interest = input("\n💭 请输入您的研究兴趣: ").strip()
                
                if not interest or interest.lower() in ['quit', 'exit', 'q']:
                    print("👋 演示结束")
                    break
                
                print("⏳ 正在生成创意...")
                ideas = system.generate_ideas(interest)
                
                if ideas:
                    self.display_ideas_summary(ideas[:2])
                else:
                    print("❌ 未能生成创意，请尝试其他描述")
                    
            except KeyboardInterrupt:
                print("\n👋 演示被中断")
                break
            except Exception as e:
                print(f"❌ 发生错误: {e}")


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='学术创意提案系统演示')
    parser.add_argument(
        '--mode',
        choices=['full', 'interactive'],
        default='full',
        help='演示模式: full(完整演示) 或 interactive(交互式)'
    )
    
    args = parser.parse_args()
    
    demo = DemoRunner()
    
    if args.mode == 'interactive':
        demo.run_interactive_demo()
    else:
        demo.run_full_demo()
    
    print("\n🎯 演示完成！")
    print("💡 提示: 运行 'python main.py --interactive' 可以体验完整的交互功能")


if __name__ == "__main__":
    main()
