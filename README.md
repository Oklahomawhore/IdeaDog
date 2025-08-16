# Academic Idea Proposal System

基于LangGraph构建的学术创意提案系统，能够自动搜索并结合不同领域的研究线索，生成创新的A+B类型研究创意。

## ✨ 功能特性

- 🔍 **多代理并行搜索** - 智能搜索不同研究领域和跨学科线索
- 🧠 **智能创意结合** - 自动生成A+B类型的跨学科研究创意  
- 📊 **质量评估系统** - 从新颖性、可行性、影响潜力多维度评估创意
- 🌐 **LangGraph工作流** - 使用先进的多代理协作框架
- 💡 **交互式体验** - 支持命令行和交互式两种使用模式
- 📄 **结果导出** - 支持将生成的创意导出为文件
- 🔬 **PDF深度分析** - 集成Nougat OCR进行学术论文深度解析
- 📚 **真实文献搜索** - 直接从arXiv获取最新研究论文
- 🎯 **三种创意模式** - 支持领域适应、混合创新、瓶颈消除三种创意生成模式
- 🤖 **LLM增强分析** - 使用大语言模型进行智能领域识别和连接性分析

## 🏗️ 系统架构

该系统使用LangGraph构建多代理工作流，包含以下组件：

```
[输入解析] → [主领域搜索] → [跨学科搜索] → [方法提取] → [创意结合] → [质量评估]
     ↓            ↓             ↓            ↓         ↓           ↓
LLM域名识别   arXiv文献搜索   发现跨学科    PDF深度     模式化       多维度
和连接分析    +PDF分析       连接点       方法提取    创意生成      质量评估
```

### 🤖 代理说明

1. **输入解析代理** - LLM增强的研究兴趣分析，智能识别主要和相关领域
2. **领域搜索代理** - 真实arXiv搜索 + PDF深度分析，提取研究方法和发现
3. **跨学科搜索代理** - 发现不同领域间的交叉点和合作机会
4. **方法提取代理** - 从文献中提取候选方法，支持PDF深度解析
5. **创意结合代理** - 基于三种模式的智能创意生成（领域适应/混合/瓶颈消除）
6. **评估代理** - 多维度评估创意质量并筛选最佳方案

### 🎨 创意生成模式

1. **Domain-adaptation (A+B)** - 将方法A应用到领域B
2. **Hybridization (A+B→C)** - 结合方法A和B创造新方法C
3. **Bottleneck elimination** - 识别和解决现有方法的瓶颈问题

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**可选 - PDF深度分析功能：**
```bash
pip install nougat-ocr
```

### 2. 环境配置

```bash
cp .env.example .env
# 编辑.env文件，添加你的API密钥
```

**必需环境变量：**
```
OPENAI_API_KEY=your_openai_api_key_here
```

**可选环境变量：**
```
OPENAI_BASE_URL=https://api.openai.com/v1  # 自定义API端点
```

### 3. 运行系统

**交互模式：**
```bash
python main.py --interactive
```

**命令行模式：**
```bash
python main.py --interest "您的研究兴趣描述"
```

**演示模式：**
```bash
python demo.py                    # 完整演示
python demo.py --mode interactive # 交互式演示
python complete_demo.py           # 包含PDF分析的完整演示
python pdf_analysis_demo.py       # PDF分析功能专项演示
```

## 🔬 PDF深度分析功能

系统集成了Facebook Research的Nougat OCR，可以对arXiv论文进行深度分析：

### 功能特点
- **自动下载** - 通过arXiv ID自动下载PDF文件
- **结构解析** - 提取章节、方程式、表格、图片信息
- **内容分析** - 识别关键概念、方法论、主要发现
- **方法提取** - 从PDF中提取候选研究方法和模型
- **线索增强** - 使用PDF分析结果增强研究线索

### 使用示例

```python
from agents.pdf_analyzer import PDFAnalyzer

# 初始化PDF分析器
analyzer = PDFAnalyzer()

# 下载并分析arXiv论文
pdf_path = analyzer.download_arxiv_pdf("1706.03762")  # Transformer论文
analysis = analyzer.analyze_pdf_with_nougat(pdf_path)

# 查看分析结果
print(f"章节数: {len(analysis['sections'])}")
print(f"关键概念: {analysis['key_concepts']}")
print(f"方法论: {analysis['methodologies']}")
```

## 📖 使用示例

### 基础使用

```python
from academic_idea_system import AcademicIdeaSystem

# 初始化系统
system = AcademicIdeaSystem()

# 生成创意
ideas = system.generate_ideas("机器学习在医疗诊断中的应用")

# 显示结果
system.print_ideas_summary(ideas)
```

### LangGraph版本

```python
from langgraph_system import LangGraphAcademicSystem

# 初始化LangGraph系统
system = LangGraphAcademicSystem()

# 生成创意
ideas = system.generate_ideas("量子计算与密码学结合")

# 获取系统信息
info = system.get_system_info()
print(f"系统类型: {info['system_type']}")
```

## 📊 示例输出

```
🎓 学术创意提案系统 - 生成结果
============================================================

【创意 1】深度学习与认知科学融合的可解释AI诊断系统
模式: Domain-adaptation (A+B)
领域: 计算机科学 × 医学 × 认知科学
描述: 将认知科学的决策理论应用到深度学习医疗诊断中，构建既准确又可解释的AI诊断系统
方法来源: 
  - Transformer注意力机制 (arXiv:1706.03762)
  - 认知负荷理论 (认知科学领域)
研究方法: 采用神经网络与认知模型结合，构建分层可解释的诊断决策过程
预期成果: 发表顶会论文；开发临床可用的可解释AI工具；建立新的评估标准
PDF分析增强: 从3篇相关论文中提取了12个候选方法，识别了8个关键技术瓶颈
评分 - 新颖性: 0.86/1.0, 可行性: 0.73/1.0, 影响潜力: 0.91/1.0

【创意 2】混合量子-经典优化的分布式机器学习
模式: Hybridization (A+B→C)  
领域: 量子计算 × 机器学习 × 分布式系统
描述: 结合量子退火算法和经典梯度优化，创建新的分布式训练方法
候选方法融合: 
  - 量子近似优化算法 (QAOA)
  - 联邦学习参数聚合
  - 异步SGD优化
创新点: 量子-经典混合优化策略，解决大规模模型训练效率问题
评分 - 新颖性: 0.94/1.0, 可行性: 0.58/1.0, 影响潜力: 0.88/1.0
```

## 🗂️ 项目结构

```
IdeaDog/
├── main.py                          # 主程序入口
├── demo.py                          # 演示脚本
├── complete_demo.py                 # 包含PDF分析的完整演示
├── pdf_analysis_demo.py             # PDF分析功能专项演示
├── academic_idea_system.py          # 基础系统实现
├── langgraph_system.py              # LangGraph版本系统
├── agents/                          # 代理模块
│   ├── input_parser.py              # LLM增强的输入解析代理
│   ├── domain_searcher.py           # arXiv搜索+PDF分析的领域搜索代理
│   ├── interdisciplinary_searcher.py# 跨学科搜索代理
│   ├── idea_combiner.py             # 基础创意结合代理
│   ├── advanced_idea_combiner.py    # 基于模式的高级创意结合代理
│   ├── method_extractor.py          # 方法提取代理（支持PDF深度分析）
│   ├── pdf_analyzer.py              # PDF深度分析器（Nougat集成）
│   └── evaluator.py                 # 评估代理
├── models/                          # 数据模型
│   ├── state.py                     # 状态定义
│   ├── idea.py                      # 创意模型
│   └── idea_patterns.py             # 创意模式定义
├── tools/                           # 工具模块
│   ├── arxiv_search.py              # arXiv搜索工具
│   └── web_search.py                # 网络搜索工具
├── utils/                           # 工具函数
│   └── text_processing.py          # 文本处理工具
├── requirements.txt                 # 依赖包列表（包含Nougat）
├── .env.example                     # 环境变量示例
└── README.md                        # 项目说明
```

## 🔧 高级功能

### 流式处理（LangGraph版本）

```python
system = LangGraphAcademicSystem()

# 流式执行，实时观察处理过程
for step in system.stream_workflow("研究兴趣"):
    print(f"步骤: {step['node']} - {step['step']}")
```

### 工作流可视化

系统支持工作流可视化，帮助理解处理过程：

```python
visualization = system.get_workflow_visualization()
print(visualization)
```

### 创意导出

```python
# 导出创意到文件
success = system.export_ideas_to_file(ideas, "my_research_ideas.txt")
```

## 📋 命令行选项

```bash
python main.py [选项]

选项:
  --interest TEXT     研究兴趣描述
  --interactive       启用交互模式  
  --export FILE       导出结果到文件
  --verbose           详细输出模式
  --help              显示帮助信息
```

## 🔬 支持的研究领域

- 🖥️ 计算机科学 (机器学习、人工智能、算法等)
- 🏥 医学 (临床诊断、精准医疗、生物医学等)
- 🧬 生物学 (基因工程、生物信息学、分子生物学等)
- ⚛️ 物理学 (量子计算、材料物理、光学等)
- 📐 数学 (应用数学、统计学、优化理论等)
- 💰 经济学 (金融科技、行为经济学等)
- 🧠 心理学 (认知科学、神经心理学等)
- 🔬 材料科学 (纳米材料、生物材料等)
- 🌍 环境科学 (气候变化、生态保护等)
- 👥 社会学 (社会网络、数字社会学等)

## 🤝 贡献指南

欢迎贡献代码和想法！请：

1. Fork 本项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📝 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 🔮 未来计划

- [x] 集成真实的学术搜索API (arXiv已集成)
- [x] 集成PDF深度分析 (Nougat OCR已集成)
- [x] 三种创意生成模式 (领域适应/混合/瓶颈消除)
- [x] LLM增强的领域识别和分析
- [ ] 集成Google Scholar API
- [ ] 添加更多评估维度和质量指标
- [ ] 支持多语言研究兴趣输入
- [ ] 开发Web界面版本
- [ ] 添加创意协作和分享功能
- [ ] 集成更多LLM模型选择
- [ ] 支持更多文档格式分析 (DOC, PPT等)
- [ ] 添加引用网络分析功能

## 📞 支持

如有问题或建议，请：
- 提交 [Issue](../../issues)
- 发送邮件联系开发团队
- 查看 [Wiki](../../wiki) 获取更多文档

---

⭐ 如果这个项目对您有帮助，请给我们一个星标！
