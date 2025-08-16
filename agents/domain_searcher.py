import logging
import os
from typing import List, Optional
from models.state import SystemState, ResearchThread
from models.idea import ResearchPaper

try:
    from langchain_community.document_loaders import ArxivLoader
    from langchain_openai import ChatOpenAI
    from langchain.schema import HumanMessage, SystemMessage
    ARXIV_AVAILABLE = True
except ImportError:
    ARXIV_AVAILABLE = False

try:
    from .pdf_analyzer import PDFAnalyzer
    PDF_ANALYZER_AVAILABLE = True
except ImportError:
    PDF_ANALYZER_AVAILABLE = False

logger = logging.getLogger(__name__)


class DomainSearcherAgent:
    """领域搜索代理 - 搜索特定领域的活跃研究线索，支持PDF深度分析"""
    
    def __init__(self, openai_api_key: Optional[str] = None, enable_pdf_analysis: bool = True):
        # 初始化LLM
        self.openai_api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if self.openai_api_key and ARXIV_AVAILABLE:
            self.llm = ChatOpenAI(
                api_key=self.openai_api_key,
                model="deepseek-reasoner",
                temperature=0.3
            )
            self.use_real_search = True
            logger.info("已启用真实arXiv搜索功能")
        else:
            self.llm = None
            self.use_real_search = False
            logger.warning("未配置OpenAI API或ArxivLoader不可用，将使用模拟搜索")
        
        # 初始化PDF分析器
        self.enable_pdf_analysis = enable_pdf_analysis and PDF_ANALYZER_AVAILABLE
        if self.enable_pdf_analysis:
            try:
                self.pdf_analyzer = PDFAnalyzer()
                logger.info("PDF分析器初始化成功")
            except Exception as e:
                logger.warning(f"PDF分析器初始化失败: {e}")
                self.enable_pdf_analysis = False
                self.pdf_analyzer = None
        else:
            self.pdf_analyzer = None
            if enable_pdf_analysis:
                logger.warning("PDF分析器不可用")
        
        # 模拟的研究热点数据库（作为备用）
        self.research_hotspots = {
            "计算机科学": [
                "大规模语言模型的效率优化",
                "联邦学习在隐私保护中的应用",
                "量子计算算法设计",
                "可解释人工智能",
                "边缘计算架构"
            ],
            "医学": [
                "精准医疗中的基因分析",
                "AI辅助医疗诊断",
                "个性化药物治疗",
                "远程医疗技术",
                "医疗数据隐私保护"
            ],
            "生物学": [
                "CRISPR基因编辑技术",
                "单细胞测序分析",
                "蛋白质结构预测",
                "合成生物学应用",
                "生物标志物发现"
            ],
            "物理学": [
                "量子纠缠应用",
                "拓扑材料研究",
                "暗物质探测",
                "核聚变技术",
                "光子计算"
            ],
            "数学": [
                "机器学习理论基础",
                "复杂网络分析",
                "概率统计新方法",
                "优化算法设计",
                "密码学数学基础"
            ]
        }
    
    def search_primary_domain(self, state: SystemState) -> SystemState:
        """
        搜索主要研究领域的活跃研究线索
        
        Args:
            state: 当前系统状态
            
        Returns:
            更新后的系统状态
        """
        logger.info(f"开始搜索主要领域: {state['primary_domain']}")
        
        primary_domain = state["primary_domain"]
        research_interest = state["research_interest"]
        
        # 获取该领域的研究线索
        if self.use_real_search:
            primary_threads = self._search_domain_with_arxiv(primary_domain, research_interest)
        else:
            primary_threads = self._search_domain_threads_simulated(primary_domain, research_interest)
        
        # 更新状态
        updated_state = state.copy()
        updated_state.update({
            "primary_threads": primary_threads,
            "current_step": "primary_domain_searched",
            "messages": state.get("messages", []) + [
                {"role": "system", "content": f"在{primary_domain}中找到{len(primary_threads)}个研究线索"}
            ]
        })
        
        logger.info(f"主要领域搜索完成，找到{len(primary_threads)}个线索")
        return updated_state
    
    def _search_domain_with_arxiv(self, domain: str, research_interest: str) -> List[ResearchThread]:
        """使用arXiv进行真实的文献搜索"""
        try:
            # 使用LLM生成搜索查询
            search_queries = self._generate_search_queries(domain, research_interest)
            
            all_threads = []
            
            for query in search_queries[:3]:  # 限制查询数量以控制API调用
                logger.info(f"正在搜索arXiv: {query}")
                
                # 使用ArxivLoader搜索
                loader = ArxivLoader(
                    query=query,
                    load_max_docs=5,  # 限制每个查询的文档数量
                    load_all_available_meta=True
                )
                
                try:
                    documents = loader.load()
                    threads = self._process_arxiv_documents(documents, domain, research_interest)
                    all_threads.extend(threads)
                    
                except Exception as e:
                    logger.warning(f"arXiv搜索失败: {e}")
                    continue
            
            # 去重并按相关性排序
            unique_threads = self._deduplicate_threads(all_threads)
            unique_threads.sort(key=lambda x: x["relevance_score"], reverse=True)
            
            return unique_threads[:8]  # 返回前8个最相关的线索
            
        except Exception as e:
            logger.error(f"arXiv搜索出错: {e}")
            # 回退到模拟搜索
            return self._search_domain_threads_simulated(domain, research_interest)
    
    def _generate_search_queries(self, domain: str, research_interest: str) -> List[str]:
        """使用LLM生成针对性的搜索查询"""
        prompt = f"""
作为学术搜索专家，请为以下研究兴趣生成3个精确的arXiv搜索查询：

研究领域: {domain}
研究兴趣: {research_interest}

要求：
1. 查询应该具体且针对性强
2. 使用英文学术术语
3. 包含相关的技术关键词
4. 每个查询应该从不同角度探索该主题
5. 查询长度适中（5-10个词）

请只返回3个查询，每行一个，不要额外解释：
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个学术搜索专家，擅长生成精确的文献搜索查询。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            queries = [line.strip() for line in response.content.strip().split('\n') if line.strip()]
            
            # 确保有查询结果
            if not queries:
                queries = [f"{domain} {research_interest}", f"recent advances {research_interest}", f"methods {research_interest}"]
            
            logger.info(f"生成的搜索查询: {queries}")
            return queries[:3]
            
        except Exception as e:
            logger.warning(f"LLM查询生成失败: {e}")
            # 回退到默认查询
            return [
                f"{domain} {research_interest}",
                f"recent advances {research_interest}",
                f"methods techniques {research_interest}"
            ]
    
    def _process_arxiv_documents(self, documents, domain: str, research_interest: str) -> List[ResearchThread]:
        """处理arXiv文档并转换为研究线索，支持PDF深度分析"""
        threads = []
        
        for doc in documents:
            try:
                metadata = doc.metadata
                content = doc.page_content
                
                # 提取基本信息
                title = metadata.get('Title', 'Unknown Title')
                authors = metadata.get('Authors', [])
                summary = metadata.get('Summary', content[:500])
                published = metadata.get('Published', '')
                entry_id = metadata.get('Entry ID', '')
                
                # 使用LLM分析文档相关性和提取关键词
                relevance_info = self._analyze_document_relevance(title, summary, research_interest)
                
                # 创建基础研究线索
                thread = ResearchThread(
                    title=title,
                    description=summary,
                    domain=domain,
                    keywords=relevance_info["keywords"],
                    source="arxiv",
                    url=entry_id,
                    relevance_score=relevance_info["relevance_score"]
                )
                
                # 如果启用PDF分析，进行深度分析
                if self.enable_pdf_analysis and self.pdf_analyzer:
                    try:
                        # 提取arXiv ID
                        arxiv_id = self._extract_arxiv_id_from_url(entry_id)
                        if arxiv_id:
                            logger.info(f"对论文进行PDF深度分析: {title[:50]}...")
                            enhanced_thread = self.pdf_analyzer.enhance_research_thread_with_pdf(
                                thread, arxiv_id
                            )
                            thread = enhanced_thread
                            logger.info("PDF深度分析完成")
                    except Exception as e:
                        logger.warning(f"PDF分析失败，使用基础信息: {e}")
                
                threads.append(thread)
                
            except Exception as e:
                logger.warning(f"处理arXiv文档失败: {e}")
                continue
        
        return threads
    
    def _extract_arxiv_id_from_url(self, url: str) -> Optional[str]:
        """从arXiv URL中提取论文ID"""
        try:
            if not url:
                return None
            
            # 处理不同格式的arXiv URL
            if "arxiv.org" in url:
                # 例如: http://arxiv.org/abs/2308.13418
                if "/abs/" in url:
                    return url.split("/abs/")[-1]
                elif "/pdf/" in url:
                    return url.split("/pdf/")[-1].replace(".pdf", "")
            
            # 如果已经是ID格式
            if url and not url.startswith("http"):
                return url
            
            return None
        except Exception as e:
            logger.warning(f"提取arXiv ID失败: {e}")
            return None
    
    def _analyze_document_relevance(self, title: str, summary: str, research_interest: str) -> dict:
        """使用LLM分析文档相关性并提取关键词"""
        prompt = f"""
分析以下学术论文与研究兴趣的相关性：

论文标题: {title}
论文摘要: {summary[:300]}...

研究兴趣: {research_interest}

请提供：
1. 相关性评分 (0.0-1.0)
2. 3-5个关键技术词汇

格式：
相关性评分: 0.X
关键词: 词汇1, 词汇2, 词汇3, 词汇4, 词汇5
"""
        
        try:
            messages = [
                SystemMessage(content="你是一个学术文献分析专家，擅长评估论文相关性和提取关键词。"),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm(messages)
            content = response.content.strip()
            
            # 解析响应
            relevance_score = 0.5  # 默认值
            keywords = []
            
            lines = content.split('\n')
            for line in lines:
                if '相关性评分' in line or 'relevance' in line.lower():
                    try:
                        score_part = line.split(':')[-1].strip()
                        relevance_score = float(score_part)
                    except:
                        pass
                elif '关键词' in line or 'keywords' in line.lower():
                    keyword_part = line.split(':')[-1].strip()
                    keywords = [kw.strip() for kw in keyword_part.split(',') if kw.strip()]
            
            # 如果没有提取到关键词，使用简单方法
            if not keywords:
                keywords = title.split()[:5]
            
            return {
                "relevance_score": max(0.0, min(1.0, relevance_score)),
                "keywords": keywords[:5]
            }
            
        except Exception as e:
            logger.warning(f"LLM文档分析失败: {e}")
            # 回退到简单分析
            return {
                "relevance_score": self._calculate_relevance(title, research_interest),
                "keywords": title.split()[:5]
            }
    
    def _deduplicate_threads(self, threads: List[ResearchThread]) -> List[ResearchThread]:
        """去重研究线索"""
        seen_titles = set()
        unique_threads = []
        
        for thread in threads:
            title_normalized = thread["title"].lower().strip()
            if title_normalized not in seen_titles:
                seen_titles.add(title_normalized)
                unique_threads.append(thread)
        
        return unique_threads
    
    def _search_domain_threads_simulated(self, domain: str, research_interest: str) -> List[ResearchThread]:
        """搜索特定领域的研究线索"""
        threads = []
        
        # 获取该领域的热点话题
        hotspots = self.research_hotspots.get(domain, [])
        
        for i, hotspot in enumerate(hotspots):
            # 计算与用户兴趣的相关性（简化计算）
            relevance_score = self._calculate_relevance(hotspot, research_interest)
            
            thread = ResearchThread(
                title=hotspot,
                description=f"关于{hotspot}的最新研究进展和应用",
                domain=domain,
                keywords=hotspot.split(),
                source="domain_database",
                url=f"https://example.com/research/{i+1}",
                relevance_score=relevance_score
            )
            threads.append(thread)
        
        # 按相关性排序
        threads.sort(key=lambda x: x["relevance_score"], reverse=True)
        
        return threads[:5]  # 返回前5个最相关的线索
    
    def _calculate_relevance(self, thread_title: str, research_interest: str) -> float:
        """计算研究线索与用户兴趣的相关性"""
        # 简化的相关性计算
        thread_words = set(thread_title.lower().split())
        interest_words = set(research_interest.lower().split())
        
        # 计算词汇重叠度
        overlap = len(thread_words.intersection(interest_words))
        total_words = len(thread_words.union(interest_words))
        
        if total_words == 0:
            return 0.0
        
        base_score = overlap / total_words
        
        # 添加一些随机性以模拟更复杂的相关性计算
        import random
        random.seed(hash(thread_title) % 1000)  # 确保结果可重现
        
        return min(base_score + random.uniform(0.1, 0.3), 1.0)
    
    def get_trending_topics(self, domain: str) -> List[str]:
        """获取某个领域的趋势话题"""
        return self.research_hotspots.get(domain, [])
    
    def simulate_paper_search(self, domain: str, keywords: List[str]) -> List[ResearchPaper]:
        """搜索论文（优先使用真实搜索，否则使用模拟）"""
        if self.use_real_search:
            return self._real_paper_search(domain, keywords)
        else:
            return self._simulated_paper_search(domain, keywords)
    
    def _real_paper_search(self, domain: str, keywords: List[str]) -> List[ResearchPaper]:
        """使用arXiv进行真实的论文搜索"""
        papers = []
        
        try:
            # 构建搜索查询
            query = f"{domain} {' '.join(keywords[:3])}"
            logger.info(f"搜索论文: {query}")
            
            loader = ArxivLoader(
                query=query,
                load_max_docs=5,
                load_all_available_meta=True
            )
            
            documents = loader.load()
            
            for doc in documents:
                try:
                    metadata = doc.metadata
                    
                    paper = ResearchPaper(
                        title=metadata.get('Title', 'Unknown Title'),
                        authors=metadata.get('Authors', []),
                        abstract=metadata.get('Summary', doc.page_content[:500]),
                        keywords=keywords + [domain],
                        url=metadata.get('Entry ID', ''),
                        published_date=metadata.get('Published', ''),
                        source="arxiv"
                    )
                    papers.append(paper)
                    
                except Exception as e:
                    logger.warning(f"处理论文数据失败: {e}")
                    continue
            
        except Exception as e:
            logger.error(f"真实论文搜索失败: {e}")
            # 回退到模拟搜索
            return self._simulated_paper_search(domain, keywords)
        
        return papers
    
    def _simulated_paper_search(self, domain: str, keywords: List[str]) -> List[ResearchPaper]:
        """模拟论文搜索（实际项目中会调用真实的学术搜索API）"""
        papers = []
        
        for i, keyword in enumerate(keywords[:3]):
            paper = ResearchPaper(
                title=f"Recent Advances in {keyword}",
                authors=[f"Author {i+1}", f"Co-Author {i+1}"],
                abstract=f"This paper presents novel approaches to {keyword} in the context of {domain}...",
                keywords=[keyword] + domain.split(),
                url=f"https://example.com/paper/{i+1}",
                published_date="2024-01-01",
                source="simulated_search"
            )
            papers.append(paper)
        
        return papers
