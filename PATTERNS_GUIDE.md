# 学术创意提案系统 - 创意模式与arXiv集成

## 新功能概述

本系统现在支持四种不同的学术创意生成模式，并集成了真实的arXiv文献搜索功能。

## 四种创意模式

### 1. Method Combination (方法组合)
**描述**: 结合两种或多种方法的优势创造新的解决方案  
**格式**: 方法A + 方法B -> 新方法C  
**示例**: Transformer + CNN -> 视觉Transformer，结合序列建模和空间特征提取

**适用场景**:
- 如果用户输入是具体方法，搜索同一领域或相关领域的方法B进行组合
- 如果输入是任务/通用路径，从文献中找到方法A和B进行组合
- 优势互补的方法组合
- 新架构设计

### 2. Problem Reframing (问题重构) 
**描述**: 重新定义问题并解决被忽视的挑战  
**格式**: 识别问题A的误假设 -> 重新定义为问题B -> 提出新解决方案  
**示例**: 传统目标检测假设静态场景 -> 重构为动态场景下的检测问题 -> 开发时序感知检测方法

**适用场景**:
- 首先识别新发现/热门研究趋势问题A及其解决方案B
- 识别A中的误假设、关键缺陷、不切实际的表述
- 引入新问题B，明确整合之前被忽视的挑战
- 挑战现有问题定义
- 重新审视研究假设

### 3. Gap Filling (空白填补)
**描述**: 识别并填补研究空白  
**格式**: 识别空白 -> 分析原因 -> 提出填补方案  
**示例**: 发现多模态学习在低资源场景下缺乏研究 -> 提出少样本多模态学习方法

**适用场景**:
- 从论文未来工作部分明确识别空白
- 通过全面综述演绎分析发现空白
- 新兴技术与传统领域的结合空白
- 理论与实践应用的差距

### 4. New Benchmark (新基准/设置)
**描述**: 提出新的评估基准或实验设置  
**格式**: 分析现有基准缺陷 -> 设计新基准 -> 验证有效性  
**示例**: 现有NLP基准缺乏对抗鲁棒性测试 -> 设计对抗性语言理解基准

**适用场景**:
- 现有基准/设置/评估方法的不足
- 数据集规模或多样性不足  
- 评估指标不够全面
- 测试场景过于理想化
- 缺乏长期稳定性测试

## arXiv集成功能

### 真实文献搜索
- 使用`langchain_community.document_loaders.ArxivLoader`
- 支持关键词搜索和元数据提取
- 自动处理搜索结果并转换为研究线索

### LLM增强搜索和分析
- **智能查询生成**: 使用LLM根据研究兴趣生成精确的arXiv搜索查询
- **领域识别**: LLM驱动的主要领域识别，替代基于规则的关键词匹配
- **相关领域分析**: 智能分析跨学科连接性，提供连接性评分和详细分析
- **文档相关性评估**: LLM评估论文与研究兴趣的匹配度
- **关键词提取**: 自动识别技术关键词和概念

### LLM驱动的领域分析流程
1. **主要领域识别**: LLM分析研究兴趣并从预定义学科中选择最合适的主要领域
2. **相关领域分析**: LLM评估其他学科的连接性，包括：
   - 连接性评分 (0.0-1.0)
   - 连接类型（方法论、理论基础、应用场景等）
   - 合作潜力分析
   - 具体交叉点识别
   - 创新机会描述
3. **搜索策略建议**: 基于领域分析为不同创意模式生成搜索策略

### 搜索流程
1. **领域分析**: LLM识别主要领域和相关领域连接性
2. **查询生成**: LLM根据研究兴趣生成多个搜索查询
3. **文献检索**: 使用ArxivLoader获取相关论文
4. **结果处理**: 提取论文元数据和摘要
5. **相关性分析**: LLM评估论文与研究兴趣的匹配度
6. **关键词提取**: 自动识别技术关键词

## 系统架构更新

### 新增组件

#### 1. IdeaPatternMatcher
- 根据研究兴趣推荐合适的创意模式
- 支持关键词匹配和语义分析

#### 2. AdvancedIdeaCombinerAgent
- 支持四种创意模式的生成
- 智能评估不同模式的适用性
- 生成模式特定的创意组合

#### 3. MethodModelExtractor
- 从搜索结果中提取候选方法和模型
- 分析方法的优势和弱点
- 支持去重和相关性排序

#### 4. 增强的InputParserAgent
- **LLM驱动的领域识别**: 替代基于关键词的规则方法
- **连接性评分**: 为相关领域提供量化的连接性评估
- **详细领域分析**: 提供深入的跨学科分析报告
- **搜索策略建议**: 为不同创意模式推荐搜索策略
- **智能回退机制**: 在LLM不可用时自动使用基于规则的方法

#### 5. 增强的DomainSearcherAgent
- 集成真实arXiv搜索
- LLM驱动的查询生成和结果分析
- 回退到模拟搜索机制

### 工作流更新

```
[开始] → [输入解析] → [主域搜索] → [跨域搜索] → [方法提取] → [创意组合] → [创意评估] → [结束]
   ↓         ↓           ↓           ↓           ↓           ↓           ↓
识别研究兴趣  解析领域    搜索热点    跨学科线索   提取候选    基于模式     质量评估
和推荐模式   和关键词    研究线索    和相关研究   方法/模型   生成创意     和排序
```

## 使用示例

### 高级LLM分析功能
```python
from agents.input_parser import InputParserAgent

# 初始化解析器
parser = InputParserAgent(openai_api_key="your-api-key")

# 获取详细领域分析
analysis = parser.get_detailed_domain_analysis("开发AI驱动的个性化医疗系统")

print(f"主要领域: {analysis['primary_domain']}")
for domain_info in analysis['related_domains']:
    print(f"相关领域: {domain_info['domain']}")
    print(f"连接性评分: {domain_info['connectivity_score']}")
    print(f"连接类型: {domain_info['connection_type']}")

# 获取搜索策略建议
strategies = parser.suggest_search_strategies("研究兴趣", analysis)
```

### 基本使用
```python
from langgraph_system import LangGraphAcademicSystem

# 初始化系统（需要OpenAI API密钥以启用完整功能）
system = LangGraphAcademicSystem(openai_api_key="your-api-key")

# 生成创意
ideas = system.generate_ideas("将大规模语言模型应用于生物学研究")

# 显示结果
for idea in ideas:
    print(f"标题: {idea.title}")
    print(f"模式: {idea.pattern_type}")
    print(f"描述: {idea.description}")
```

### 流式处理
```python
# 实时观察处理过程
for step in system.stream_workflow("量子机器学习算法优化"):
    print(f"完成步骤: {step['node']} - {step['step']}")
```

### 模式推荐
```python
from models.idea_patterns import IdeaPatternMatcher

matcher = IdeaPatternMatcher()
patterns = matcher.suggest_pattern_for_interest("改进现有的深度学习模型")
print(f"推荐模式: {[p.value for p in patterns]}")
# 输出可能包含: method_combination, problem_reframing, gap_filling, new_benchmark
```

## 配置要求

### 环境变量
```bash
OPENAI_API_KEY=your-openai-api-key  # 用于LLM功能
```

### 依赖包
- `langchain-community` - arXiv集成
- `langchain-openai` - OpenAI LLM
- `arxiv` - arXiv API客户端

### 可选配置
- 如果没有提供OpenAI API密钥，系统会回退到模拟模式
- arXiv搜索失败时会自动使用本地数据库

## 性能优化

### 搜索限制
- 每个查询最多获取5篇论文
- 最多生成3个搜索查询
- 总体限制前8个最相关的研究线索

### 缓存机制
- 支持去重以避免重复结果
- 按相关性评分排序

### 错误处理
- 完整的异常处理和日志记录
- 自动回退机制
- 用户友好的错误信息

## 运行演示

```bash
# 运行LLM领域分析演示
python test_llm_parser.py

# 运行完整功能演示
python demo_patterns.py

# 运行交互式系统
python main.py --interactive
```

## 扩展性

系统设计为模块化架构，便于扩展：

1. **新的创意模式**: 继承基础模式类
2. **额外搜索源**: 实现搜索接口
3. **自定义评估**: 重写评估方法
4. **新的LLM**: 替换OpenAI客户端

## 未来改进方向

1. **多语言支持**: 支持中文学术数据库
2. **更多创意模式**: 基于用户反馈添加新模式
3. **智能推荐**: 基于历史数据的个性化推荐
4. **协作功能**: 支持团队协作和创意分享
5. **可视化界面**: Web界面和图形化工作流编辑器
