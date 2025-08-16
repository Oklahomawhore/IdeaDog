import re
import json
import logging
import os
from typing import List, Dict, Optional
from models.state import SystemState

try:
    from langchain_openai import ChatOpenAI
    from langchain.schema import HumanMessage, SystemMessage
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False

logger = logging.getLogger(__name__)


class InputParserAgent:
    """输入解析代理 - 分析用户研究兴趣并识别相关领域"""
    
    def __init__(self, openai_api_key: Optional[str] = None):
        # 初始化LLM
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if self.openai_api_key and LLM_AVAILABLE:
            self.llm = ChatOpenAI(
                api_key=self.openai_api_key,
                model="deepseek-reasoner",
                temperature=0.2  # 较低温度以获得更一致的结果
            )
            self.use_llm = True
            logger.info("已启用LLM驱动的领域识别")
        else:
            self.llm = None
            self.use_llm = False
            logger.warning("未配置OpenAI API或LangChain不可用，将使用基于规则的方法")
        
        # 预定义的学科领域映射（作为备用）
        self.domain_keywords = {
            "计算机科学": ["机器学习", "深度学习", "人工智能", "计算机视觉", "自然语言处理", "算法", "数据结构"],
            "医学": ["医疗", "临床", "病理学", "药理学", "诊断", "治疗", "健康"],
            "生物学": ["基因", "蛋白质", "细胞", "分子生物学", "生物信息学", "进化"],
            "物理学": ["量子", "粒子", "光学", "热力学", "电磁学", "相对论"],
            "数学": ["统计", "概率", "代数", "几何", "微积分", "数论"],
            "经济学": ["金融", "市场", "经济模型", "博弈论", "宏观经济", "微观经济"],
            "心理学": ["认知", "行为", "神经科学", "发展心理学", "社会心理学"],
            "材料科学": ["纳米材料", "复合材料", "材料性能", "材料设计"],
            "环境科学": ["气候变化", "环境保护", "生态系统", "可持续发展"],
            "社会学": ["社会网络", "社会行为", "文化研究", "人口学"]
        }
    
    def __call__(self, state: SystemState) -> SystemState:
        return self.parse_input(state)

    def parse_input(self, state: SystemState) -> SystemState:
        """
        解析用户输入，识别主要研究领域和相关领域
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info(f"开始解析用户输入: {state['research_interest']}")
        
        research_interest = state["research_interest"].lower()
        
        # 识别主要研究领域
        if self.use_llm:
            primary_domain = self._identify_primary_domain_with_llm(state["research_interest"])
            related_domains = self._identify_related_domains_with_llm(state["research_interest"], primary_domain)
        else:
            primary_domain = self._identify_primary_domain_rule_based(research_interest)
            related_domains = self._identify_related_domains_rule_based(research_interest, primary_domain)
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "primary_domain": primary_domain,
            "related_domains": related_domains,
            "current_step": "input_parsed",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"已识别主要领域: {primary_domain}, 相关领域: {', '.join(related_domains)}"}
            ]
        })
        
        logger.info(f"解析完成 - 主要领域: {primary_domain}, 相关领域: {related_domains}")
        return updated_state
    
    def _identify_primary_domain_with_llm(self, research_interest: str) -> str:
        """使用LLM识别主要研究领域"""
        prompt = f"""
分析以下研究兴趣，识别其所属的主要学科领域。

研究兴趣: {research_interest}

请从以下学科领域中选择最合适的一个作为主要领域：
- 计算机科学
- 医学
- 生物学
- 物理学
- 数学
- 经济学
- 心理学
- 材料科学
- 环境科学
- 社会学
- 化学
- 工程学
- 教育学
- 法学
- 语言学

如果不属于上述任何领域，请选择"跨学科研究"。

请只返回领域名称，不要解释：
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个学术领域分类专家，能够准确识别研究主题所属的学科领域。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            primary_domain = response.content.strip()
            
            # 验证返回的领域是否在预定义列表中
            valid_domains = [
                "计算机科学", "医学", "生物学", "物理学", "数学", "经济学", "心理学",
                "材料科学", "环境科学", "社会学", "化学", "工程学", "教育学", "法学", "语言学", "跨学科研究"
            ]
            
            if primary_domain not in valid_domains:
                logger.warning(f"LLM返回了未知领域: {primary_domain}, 使用默认值")
                primary_domain = "跨学科研究"
            
            logger.info(f"LLM识别的主要领域: {primary_domain}")
            return primary_domain
            
        except Exception as e:
            logger.error(f"LLM领域识别失败: {e}")
            # 回退到基于规则的方法
            return self._identify_primary_domain_rule_based(research_interest.lower())
    
    def _identify_related_domains_with_llm(self, research_interest: str, primary_domain: str) -> List[str]:
        """使用LLM识别相关领域并评估连接性"""
        prompt = f"""
分析以下研究兴趣，找出与主要领域相关的其他学科领域，用于跨学科创意搜索。

研究兴趣: {research_interest}
主要领域: {primary_domain}

请分析这个研究主题可能涉及或受益于哪些其他学科领域，并为每个相关领域评估连接性评分（0.0-1.0）。

考虑因素：
1. 方法论的借鉴可能性
2. 理论基础的共通性
3. 应用场景的重叠度
4. 跨领域合作的潜力
5. 技术迁移的可行性

请返回JSON格式的结构化输出，包含最多5个相关领域：

{{
    "related_domains": [
        {{
            "domain": "领域名称",
            "connectivity_score": 0.X,
            "connection_reason": "连接原因简述"
        }}
    ]
}}

可选的学科领域包括：
计算机科学、医学、生物学、物理学、数学、经济学、心理学、材料科学、环境科学、社会学、化学、工程学、教育学、法学、语言学

请确保不包含主要领域本身：
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个跨学科研究专家，擅长识别不同学科之间的连接性和合作潜力。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            # 尝试解析JSON响应
            try:
                data = json.loads(content)
                related_domains_data = data.get("related_domains", [])
                
                # 提取领域名称和评分
                related_domains = []
                for domain_info in related_domains_data:
                    domain_name = domain_info.get("domain", "")
                    connectivity_score = domain_info.get("connectivity_score", 0.0)
                    
                    if domain_name and domain_name != primary_domain:
                        related_domains.append({
                            "name": domain_name,
                            "score": connectivity_score,
                            "reason": domain_info.get("connection_reason", "")
                        })
                
                # 按连接性评分排序
                related_domains.sort(key=lambda x: x["score"], reverse=True)
                
                # 返回前3个领域的名称
                domain_names = [d["name"] for d in related_domains[:3]]
                
                logger.info(f"LLM识别的相关领域: {domain_names}")
                return domain_names
                
            except json.JSONDecodeError as e:
                logger.warning(f"LLM返回的JSON格式无效: {e}")
                # 尝试简单解析
                return self._parse_simple_domain_list(content, primary_domain)
                
        except Exception as e:
            logger.error(f"LLM相关领域识别失败: {e}")
            # 回退到基于规则的方法
            return self._identify_related_domains_rule_based(research_interest.lower(), primary_domain)
    
    def _parse_simple_domain_list(self, content: str, primary_domain: str) -> List[str]:
        """简单解析LLM返回的领域列表（当JSON解析失败时）"""
        valid_domains = [
            "计算机科学", "医学", "生物学", "物理学", "数学", "经济学", "心理学",
            "材料科学", "环境科学", "社会学", "化学", "工程学", "教育学", "法学", "语言学"
        ]
        
        found_domains = []
        for domain in valid_domains:
            if domain in content and domain != primary_domain:
                found_domains.append(domain)
        
        return found_domains[:3]
    
    def _identify_primary_domain_rule_based(self, text: str) -> str:
        """识别主要研究领域"""
        domain_scores = {}
        
        for domain, keywords in self.domain_keywords.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    score += 1
            domain_scores[domain] = score
        
        # 返回得分最高的领域
        if domain_scores and max(domain_scores.values()) > 0:
            primary_domain = max(domain_scores, key=domain_scores.get)
        else:
            primary_domain = "跨学科研究"
        
        return primary_domain
    
    def _identify_related_domains_rule_based(self, text: str, primary_domain: str) -> List[str]:
        """识别相关研究领域"""
        related_domains = []
        
        # 预定义的领域关联关系
        domain_relations = {
            "计算机科学": ["数学", "物理学", "心理学", "医学"],
            "医学": ["生物学", "计算机科学", "心理学", "材料科学"],
            "生物学": ["医学", "计算机科学", "数学", "环境科学"],
            "物理学": ["数学", "计算机科学", "材料科学"],
            "数学": ["计算机科学", "物理学", "经济学"],
            "经济学": ["数学", "心理学", "社会学", "计算机科学"],
            "心理学": ["医学", "计算机科学", "社会学"],
            "材料科学": ["物理学", "计算机科学"],
            "环境科学": ["生物学", "经济学", "社会学"],
            "社会学": ["心理学", "经济学", "计算机科学"]
        }
        
        # 获取主要领域的相关领域
        if primary_domain in domain_relations:
            potential_related = domain_relations[primary_domain]
            
            # 检查文本中是否提到这些相关领域
            for domain in potential_related:
                if domain != primary_domain:
                    keywords = self.domain_keywords.get(domain, [])
                    for keyword in keywords:
                        if keyword in text:
                            if domain not in related_domains:
                                related_domains.append(domain)
                            break
        
        # 如果没有找到相关领域，返回一些通用的跨学科领域
        if not related_domains:
            related_domains = ["数学", "计算机科学"] if primary_domain != "计算机科学" else ["数学", "物理学"]
        
        return related_domains[:3]  # 限制为最多3个相关领域
    
    def extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 简单的关键词提取（实际项目中可以使用更复杂的NLP技术）
        # 移除常见停用词
        stop_words = {"的", "在", "和", "与", "对", "为", "是", "有", "这", "该", "等", "及", "以", "中", "通过"}
        
        # 使用正则表达式分割文本
        words = re.findall(r'\b\w+\b', text.lower())
        
        # 过滤停用词和短词
        keywords = [word for word in words if len(word) > 1 and word not in stop_words]
        
        # 返回前10个最相关的词（这里简化处理）
        return keywords[:10]
    
    def get_detailed_domain_analysis(self, research_interest: str) -> Dict:
        """获取详细的领域分析，包括连接性评分和连接原因"""
        if not self.use_llm:
            logger.warning("详细领域分析需要LLM支持")
            return {"primary_domain": "", "related_domains": []}
        
        # 识别主要领域
        primary_domain = self._identify_primary_domain_with_llm(research_interest)
        
        # 获取详细的相关领域分析
        detailed_analysis = self._get_detailed_related_domains(research_interest, primary_domain)
        
        return {
            "primary_domain": primary_domain,
            "related_domains": detailed_analysis
        }
    
    def _get_detailed_related_domains(self, research_interest: str, primary_domain: str) -> List[Dict]:
        """获取详细的相关领域分析"""
        prompt = f"""
深度分析以下研究兴趣的跨学科潜力，提供详细的相关领域分析。

研究兴趣: {research_interest}
主要领域: {primary_domain}

请分析与此研究主题相关的其他学科领域，评估每个领域的：
1. 连接性评分 (0.0-1.0)
2. 连接类型（方法论、理论基础、应用场景、技术工具等）
3. 合作潜力
4. 具体的交叉点

返回JSON格式的详细分析，包含最多6个相关领域：

{{
    "analysis_summary": "整体跨学科潜力概述",
    "related_domains": [
        {{
            "domain": "领域名称",
            "connectivity_score": 0.X,
            "connection_type": "连接类型",
            "collaboration_potential": "合作潜力描述",
            "specific_intersections": ["交叉点1", "交叉点2", "交叉点3"],
            "methodology_overlap": "方法论重叠度描述",
            "innovation_opportunities": "创新机会描述"
        }}
    ]
}}

可选学科领域：计算机科学、医学、生物学、物理学、数学、经济学、心理学、材料科学、环境科学、社会学、化学、工程学、教育学、法学、语言学
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个跨学科研究专家和创新顾问，专门分析不同学科之间的深层连接和合作机会。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            try:
                data = json.loads(content)
                return data.get("related_domains", [])
            except json.JSONDecodeError:
                logger.warning("详细分析JSON解析失败")
                return []
                
        except Exception as e:
            logger.error(f"详细领域分析失败: {e}")
            return []
    
    def suggest_search_strategies(self, research_interest: str, domain_analysis: Dict) -> Dict:
        """基于领域分析建议搜索策略"""
        if not self.use_llm:
            return {"strategies": []}
        
        primary_domain = domain_analysis.get("primary_domain", "")
        related_domains = domain_analysis.get("related_domains", [])
        
        prompt = f"""
基于以下领域分析，为学术创意搜索制定策略建议。

研究兴趣: {research_interest}
主要领域: {primary_domain}
相关领域分析: {json.dumps(related_domains, ensure_ascii=False, indent=2)}

请针对不同的创意模式提供搜索策略建议：
1. Method Combination (方法组合): 结合方法A和方法B
2. Problem Reframing (问题重构): 重新定义问题并解决被忽视的挑战
3. Gap Filling (空白填补): 识别并填补研究空白
4. New Benchmark (新基准): 提出新的评估基准或设置

返回JSON格式：
{{
    "search_strategies": [
        {{
            "pattern_type": "创意模式类型（Method Combination/Problem Reframing/Gap Filling/New Benchmark）",
            "recommended_domains": ["推荐搜索的领域"],
            "search_focus": "搜索重点",
            "key_methodologies": ["关键方法论"],
            "search_keywords": ["搜索关键词"]
        }}
    ],
    "priority_combinations": [
        {{
            "domain_pair": ["领域1", "领域2"],
            "synergy_score": 0.X,
            "innovation_potential": "创新潜力描述"
        }}
    ]
}}
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个学术研究策略专家，擅长设计高效的跨学科研究搜索策略。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            content = response.content.strip()
            
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.warning("搜索策略JSON解析失败")
                return {"search_strategies": [], "priority_combinations": []}
                
        except Exception as e:
            logger.error(f"搜索策略生成失败: {e}")
            return {"search_strategies": [], "priority_combinations": []}
