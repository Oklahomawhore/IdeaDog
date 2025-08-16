#!/usr/bin/env python3
"""
PDF分析演示脚本 - 展示Nougat集成的PDF分析功能
"""

import os
import sys
import logging
from typing import List
from pathlib import Path

# 添加项目根目录到Python路径
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from agents.pdf_analyzer import PDFAnalyzer, EnhancedPDFMethodExtractor
    from models.state import ResearchThread
    from dotenv import load_dotenv
    
    # 加载环境变量
    load_dotenv()
    
    # 配置日志
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('pdf_analysis_demo.log')
        ]
    )
    
    logger = logging.getLogger(__name__)
    
except ImportError as e:
    print(f"导入模块失败: {e}")
    print("请确保已安装所有必需的依赖项：")
    print("pip install -r requirements.txt")
    sys.exit(1)


def demo_pdf_download_and_analysis():
    """演示PDF下载和分析功能"""
    print("\\n" + "="*60)
    print("PDF分析演示 - Nougat集成功能")
    print("="*60)
    
    # 初始化PDF分析器
    try:
        pdf_analyzer = PDFAnalyzer()
        print("✓ PDF分析器初始化成功")
    except Exception as e:
        print(f"✗ PDF分析器初始化失败: {e}")
        print("注意：如果没有安装Nougat，系统将回退到基础文本提取")
        return
    
    # 测试用的arXiv ID列表（知名的机器学习论文）
    test_arxiv_ids = [
        "1706.03762",  # Attention Is All You Need (Transformer)
        "2005.14165",  # GPT-3
        "2010.11929",  # CLIP
    ]
    
    print(f"\\n将分析以下arXiv论文:")
    for i, arxiv_id in enumerate(test_arxiv_ids, 1):
        print(f"{i}. arXiv:{arxiv_id}")
    
    # 选择一个论文进行演示
    selected_id = test_arxiv_ids[0]
    print(f"\\n正在分析论文: arXiv:{selected_id}")
    
    try:
        # 下载PDF
        print("\\n步骤1: 下载PDF文件...")
        pdf_path = pdf_analyzer.download_arxiv_pdf(selected_id)
        
        if pdf_path:
            print(f"✓ PDF下载成功: {pdf_path}")
            
            # 分析PDF
            print("\\n步骤2: 使用Nougat分析PDF...")
            analysis_result = pdf_analyzer.analyze_pdf_with_nougat(pdf_path)
            
            if analysis_result:
                print("✓ PDF分析完成")
                display_analysis_results(analysis_result)
                
                # 演示研究线索增强
                print("\\n步骤3: 增强研究线索...")
                demo_thread_enhancement(pdf_analyzer, selected_id)
                
                # 演示方法提取
                print("\\n步骤4: 提取候选方法...")
                demo_method_extraction(analysis_result)
                
            else:
                print("✗ PDF分析失败")
        else:
            print("✗ PDF下载失败")
            
    except Exception as e:
        logger.error(f"演示过程中出错: {e}")
        print(f"✗ 演示失败: {e}")
    
    finally:
        # 清理临时文件
        pdf_analyzer.cleanup()
        print("\\n✓ 临时文件清理完成")


def display_analysis_results(analysis: dict):
    """显示PDF分析结果"""
    print("\\n" + "-"*50)
    print("PDF分析结果:")
    print("-"*50)
    
    # 显示基本信息
    print(f"标题: {analysis.get('title', 'N/A')}")
    print(f"章节数量: {len(analysis.get('sections', []))}")
    print(f"方程式数量: {len(analysis.get('equations', []))}")
    print(f"表格数量: {len(analysis.get('tables', []))}")
    print(f"图片数量: {len(analysis.get('figures', []))}")
    
    # 显示摘要
    abstract = analysis.get('abstract', '')
    if abstract:
        print(f"\\n摘要预览:")
        print(abstract[:200] + "..." if len(abstract) > 200 else abstract)
    
    # 显示关键概念
    key_concepts = analysis.get('key_concepts', [])
    if key_concepts:
        print(f"\\n关键概念:")
        for concept in key_concepts[:5]:
            print(f"  • {concept}")
    
    # 显示方法论
    methodologies = analysis.get('methodologies', [])
    if methodologies:
        print(f"\\n识别的方法论:")
        for i, method in enumerate(methodologies[:3], 1):
            print(f"  {i}. {method}")
    
    # 显示主要发现
    findings = analysis.get('findings', [])
    if findings:
        print(f"\\n主要发现:")
        for i, finding in enumerate(findings[:3], 1):
            print(f"  {i}. {finding}")


def demo_thread_enhancement(pdf_analyzer: PDFAnalyzer, arxiv_id: str):
    """演示研究线索增强"""
    # 创建一个模拟的研究线索
    original_thread = ResearchThread(
        title="基础研究线索",
        description="这是一个来自arXiv搜索的基础研究线索",
        domain="计算机科学",
        keywords=["machine learning", "neural network"],
        source="arxiv",
        url=f"http://arxiv.org/abs/{arxiv_id}",
        relevance_score=0.7
    )
    
    print(f"原始线索关键词数量: {len(original_thread['keywords'])}")
    
    # 增强研究线索
    enhanced_thread = pdf_analyzer.enhance_research_thread_with_pdf(original_thread, arxiv_id)
    
    print(f"增强后关键词数量: {len(enhanced_thread.get('keywords', []))}")
    
    # 显示增强信息
    if 'pdf_analysis' in enhanced_thread:
        pdf_info = enhanced_thread['pdf_analysis']
        print("\\nPDF分析增强信息:")
        print(f"  • 方法论数量: {len(pdf_info.get('methodologies', []))}")
        print(f"  • 主要发现数量: {len(pdf_info.get('key_findings', []))}")
        print(f"  • 章节数量: {pdf_info.get('section_count', 0)}")
        print(f"  • 方程式数量: {pdf_info.get('equation_count', 0)}")


def demo_method_extraction(analysis: dict):
    """演示方法提取"""
    try:
        from agents.pdf_analyzer import PDFAnalyzer
        
        pdf_analyzer = PDFAnalyzer()
        methods = pdf_analyzer.extract_methods_from_pdf_analysis(analysis, "计算机科学")
        
        print(f"从PDF分析中提取到 {len(methods)} 个候选方法:")
        
        for i, method in enumerate(methods, 1):
            print(f"\\n方法 {i}:")
            print(f"  名称: {method['name']}")
            print(f"  描述: {method['description'][:100]}...")
            print(f"  强项: {', '.join(method['strengths'])}")
            print(f"  弱点: {', '.join(method['weaknesses'])}")
            print(f"  相关性评分: {method['relevance_score']:.2f}")
            
    except Exception as e:
        print(f"方法提取演示失败: {e}")


def demo_enhanced_method_extractor():
    """演示增强的方法提取器"""
    print("\\n" + "="*60)
    print("增强方法提取器演示")
    print("="*60)
    
    try:
        extractor = EnhancedPDFMethodExtractor()
        
        # 测试arXiv ID列表
        test_ids = ["1706.03762", "2005.14165"]  # Transformer, GPT-3
        
        print(f"正在从 {len(test_ids)} 篇论文中提取方法...")
        
        methods = extractor.extract_methods_from_arxiv_papers(test_ids, "自然语言处理")
        
        print(f"\\n提取到 {len(methods)} 个方法:")
        
        for i, method in enumerate(methods[:3], 1):  # 只显示前3个
            print(f"\\n方法 {i}:")
            print(f"  名称: {method['name']}")
            print(f"  领域: {method['domain']}")
            print(f"  描述: {method['description'][:150]}...")
            print(f"  强项: {', '.join(method['strengths'][:2])}")
            print(f"  论文标题: {method['paper_title'][:50]}...")
            
    except Exception as e:
        print(f"增强方法提取器演示失败: {e}")


def main():
    """主演示函数"""
    print("学术创意提案系统 - PDF分析演示")
    print("本演示将展示Nougat集成的PDF分析功能")
    
    # 检查API密钥
    if not os.getenv("OPENAI_API_KEY"):
        print("\\n警告: 未设置OPENAI_API_KEY环境变量")
        print("某些功能可能无法正常工作")
    
    # 检查依赖
    try:
        from nougat import NougatModel
        print("✓ Nougat已安装")
    except ImportError:
        print("✗ Nougat未安装，请运行: pip install nougat-ocr")
        print("演示将继续，但PDF分析功能会受限")
    
    try:
        import arxiv
        print("✓ arXiv库已安装")
    except ImportError:
        print("✗ arXiv库未安装，请运行: pip install arxiv")
        return
    
    print("\\n开始演示...")
    
    # 主要演示
    demo_pdf_download_and_analysis()
    
    # 增强方法提取器演示
    # demo_enhanced_method_extractor()
    
    print("\\n" + "="*60)
    print("演示完成！")
    print("="*60)


if __name__ == "__main__":
    main()
