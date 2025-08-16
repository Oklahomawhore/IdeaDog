import re
from typing import List, Set, Dict
from collections import Counter

# 尝试导入jieba，如果不可用则使用替代方案
try:
    import jieba
    JIEBA_AVAILABLE = True
except ImportError:
    JIEBA_AVAILABLE = False


class TextProcessor:
    """文本处理工具类"""
    
    def __init__(self):
        # 中文停用词列表
        self.stop_words = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也',
            '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这', '那',
            '他', '她', '它', '我们', '你们', '他们', '什么', '哪', '怎么', '为什么', '因为', '所以',
            '但是', '然后', '如果', '虽然', '虽说', '虽', '不过', '可是', '可', '能', '能够', '应该',
            '必须', '需要', '想', '要', '会', '可能', '也许', '大概', '或许', '肯定', '一定', '当然',
            '对', '对于', '关于', '由于', '通过', '根据', '按照', '依据', '基于', '为了', '以便',
            '以及', '以及', '还有', '另外', '此外', '而且', '并且', '同时', '不仅', '不但', '不只',
            '等', '等等', '之类', '诸如', '比如', '例如', '如', '像', '似乎', '好像', '仿佛'
        }
        
        # 英文停用词列表
        self.english_stop_words = {
            'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from', 'has', 'he', 'in',
            'is', 'it', 'its', 'of', 'on', 'that', 'the', 'to', 'was', 'will', 'with', 'the',
            'this', 'but', 'they', 'have', 'had', 'what', 'said', 'each', 'which', 'she', 'do',
            'how', 'their', 'if', 'up', 'out', 'many', 'then', 'them', 'these', 'so', 'some',
            'her', 'would', 'make', 'like', 'into', 'him', 'time', 'two', 'more', 'go', 'no',
            'way', 'could', 'my', 'than', 'first', 'been', 'call', 'who', 'its', 'now', 'find',
            'long', 'down', 'day', 'did', 'get', 'come', 'made', 'may', 'part'
        }
        
        # 学术关键词增强词典
        self.academic_keywords = {
            '研究', '分析', '方法', '技术', '应用', '系统', '模型', '算法', '理论', '实验',
            '数据', '结果', '问题', '解决', '创新', '发展', '改进', '优化', '评估', '验证',
            'research', 'analysis', 'method', 'technique', 'application', 'system', 'model',
            'algorithm', 'theory', 'experiment', 'data', 'result', 'problem', 'solution',
            'innovation', 'development', 'improvement', 'optimization', 'evaluation', 'validation'
        }
    
    def extract_keywords(self, text: str, max_keywords: int = 10) -> List[str]:
        """
        从文本中提取关键词
        
        Args:
            text: 输入文本
            max_keywords: 最大关键词数量
            
        Returns:
            关键词列表
        """
        # 中英文混合处理
        keywords = []
        
        # 处理中文部分
        chinese_keywords = self._extract_chinese_keywords(text)
        keywords.extend(chinese_keywords)
        
        # 处理英文部分
        english_keywords = self._extract_english_keywords(text)
        keywords.extend(english_keywords)
        
        # 去重并按重要性排序
        keyword_counter = Counter(keywords)
        
        # 学术关键词权重提升
        for keyword in keyword_counter:
            if keyword.lower() in self.academic_keywords:
                keyword_counter[keyword] *= 2
        
        # 返回前N个关键词
        top_keywords = [kw for kw, _ in keyword_counter.most_common(max_keywords)]
        return top_keywords
    
    def _extract_chinese_keywords(self, text: str) -> List[str]:
        """提取中文关键词"""
        # 使用jieba分词（如果可用）
        if JIEBA_AVAILABLE:
            try:
                words = jieba.lcut(text)
            except:
                # 如果jieba分词失败，使用正则表达式
                words = re.findall(r'[\u4e00-\u9fff]+', text)
        else:
            # jieba不可用时，使用简单的中文字符匹配
            words = re.findall(r'[\u4e00-\u9fff]+', text)
        
        # 过滤停用词和短词
        keywords = []
        for word in words:
            if (len(word) > 1 and 
                word not in self.stop_words and 
                not re.match(r'^[0-9]+$', word)):
                keywords.append(word)
        
        return keywords
    
    def _extract_english_keywords(self, text: str) -> List[str]:
        """提取英文关键词"""
        # 提取英文单词
        english_words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        # 过滤停用词和短词
        keywords = []
        for word in english_words:
            if (len(word) > 2 and 
                word not in self.english_stop_words):
                keywords.append(word)
        
        return keywords
    
    def calculate_text_similarity(self, text1: str, text2: str) -> float:
        """
        计算两个文本的相似度
        
        Args:
            text1: 第一个文本
            text2: 第二个文本
            
        Returns:
            相似度评分 (0-1)
        """
        # 提取关键词
        keywords1 = set(self.extract_keywords(text1, 20))
        keywords2 = set(self.extract_keywords(text2, 20))
        
        if not keywords1 or not keywords2:
            return 0.0
        
        # 计算Jaccard相似度
        intersection = len(keywords1.intersection(keywords2))
        union = len(keywords1.union(keywords2))
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def clean_text(self, text: str) -> str:
        """
        清理文本
        
        Args:
            text: 输入文本
            
        Returns:
            清理后的文本
        """
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)
        
        # 移除特殊字符（保留中英文、数字和基本标点）
        text = re.sub(r'[^\u4e00-\u9fff\w\s.,!?;:()[\]{}"\'-]', '', text)
        
        # 移除首尾空白
        text = text.strip()
        
        return text
    
    def summarize_text(self, text: str, max_length: int = 200) -> str:
        """
        文本摘要生成
        
        Args:
            text: 输入文本
            max_length: 最大长度
            
        Returns:
            摘要文本
        """
        if len(text) <= max_length:
            return text
        
        # 按句子分割
        sentences = re.split(r'[。！？.!?]', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return text[:max_length] + "..."
        
        # 简单的摘要策略：选择前几个句子
        summary = ""
        for sentence in sentences:
            if len(summary + sentence) > max_length:
                break
            summary += sentence + "。"
        
        if not summary:
            summary = text[:max_length] + "..."
        
        return summary
    
    def identify_research_domains(self, text: str) -> List[str]:
        """
        识别文本中的研究领域
        
        Args:
            text: 输入文本
            
        Returns:
            识别出的研究领域列表
        """
        domain_patterns = {
            '计算机科学': [
                r'计算机|电脑|软件|硬件|编程|算法|数据结构|人工智能|机器学习|深度学习',
                r'computer|software|hardware|programming|algorithm|AI|machine learning|deep learning'
            ],
            '医学': [
                r'医学|医疗|临床|病理|药理|诊断|治疗|健康|疾病|患者|医院',
                r'medical|clinical|pathology|diagnosis|treatment|health|disease|patient|hospital'
            ],
            '生物学': [
                r'生物|基因|蛋白质|细胞|分子|遗传|进化|生态|生命科学',
                r'biology|gene|protein|cell|molecular|genetic|evolution|ecology|life science'
            ],
            '物理学': [
                r'物理|量子|粒子|光学|热力学|电磁|相对论|力学',
                r'physics|quantum|particle|optics|thermodynamics|electromagnetic|relativity'
            ],
            '数学': [
                r'数学|统计|概率|代数|几何|微积分|数论|拓扑',
                r'mathematics|statistics|probability|algebra|geometry|calculus|topology'
            ],
            '经济学': [
                r'经济|金融|市场|贸易|投资|货币|银行|股票',
                r'economics|finance|market|trade|investment|currency|bank|stock'
            ]
        }
        
        identified_domains = []
        text_lower = text.lower()
        
        for domain, patterns in domain_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    if domain not in identified_domains:
                        identified_domains.append(domain)
                    break
        
        return identified_domains
    
    def generate_research_keywords(self, domain: str, topic: str) -> List[str]:
        """
        基于领域和主题生成研究关键词
        
        Args:
            domain: 研究领域
            topic: 研究主题
            
        Returns:
            生成的关键词列表
        """
        base_keywords = self.extract_keywords(topic, 5)
        
        # 领域特定关键词
        domain_specific = {
            '计算机科学': ['算法', '数据挖掘', '人工智能', '软件工程', '计算复杂性'],
            '医学': ['临床试验', '病理分析', '药物研发', '医疗器械', '精准医疗'],
            '生物学': ['基因组学', '蛋白质组学', '细胞生物学', '分子生物学', '生物信息学'],
            '物理学': ['理论物理', '实验物理', '量子力学', '统计物理', '凝聚态物理'],
            '数学': ['应用数学', '纯数学', '数值分析', '运筹学', '概率论'],
            '经济学': ['宏观经济', '微观经济', '计量经济学', '行为经济学', '发展经济学']
        }
        
        domain_keywords = domain_specific.get(domain, [])
        
        # 组合关键词
        all_keywords = base_keywords + domain_keywords
        
        # 去重
        unique_keywords = []
        for kw in all_keywords:
            if kw not in unique_keywords:
                unique_keywords.append(kw)
        
        return unique_keywords[:10]
