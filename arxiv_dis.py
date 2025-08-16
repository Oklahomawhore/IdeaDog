# %% [markdown]
# Arxiv has more than 1.5m articles in many fields of study. It was founded by Paul Ginsparg in 1991 and maintained and operated by Cornell University.
# 
# In this kernel I work with metadata information from this dataset: https://www.kaggle.com/Cornell-University/arxiv
# 
# It contains metadata of papers and information about citations.
# 
# Let's see what interesting insights can be extracted form this data!
# 
# *Work is still in progress*
# 
# ![](https://storage.googleapis.com/kaggle-public-downloads/arXiv.JPG)

# %% [markdown]
# Install dependencies

# %%

# %%
# import libraries

import numpy as np
import pandas as pd
import gc
import os
import json
from collections import Counter, defaultdict
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.gridspec import GridSpec
import re
from datetime import datetime
from typing import List, Tuple, Dict
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

# Configure matplotlib for non-interactive use
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

year_pattern = r'([1-2][0-9]{3})'

# Define CS categories we're interested in
CS_CATEGORIES = {'cs.AI', 'cs.CL', 'cs.CV', 'cs.LG'}
RECENT_YEARS = list(range(2021, 2026))  # 2021-2025

# Set matplotlib and seaborn style
plt.style.use('default')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

# Create output directory for figures
OUTPUT_DIR = '/data/wangshu/wangshu_code/IdeaDog/figures'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def get_metadata():
    """Generator to read metadata from JSON file line by line."""
    with open('/data/wangshu/wangshu_code/IdeaDog/arxiv-metadata-oai-snapshot.json', 'r') as f:
        for line in f:
            yield line

def extract_year_from_paper(paper: dict) -> int:
    """Extract year from paper metadata with proper type hints."""
    if paper.get('journal-ref'):
        year_match = re.search(year_pattern, paper['journal-ref'])
        if year_match:
            year = int(year_match.group(1))
            if 1991 <= year <= 2025:
                return year
    
    # Fallback: try to extract from id (format: category/YYMMnnn)
    if paper.get('id'):
        try:
            # arXiv IDs after April 2007 have format YYMM.NNNN
            if '.' in paper['id'] and len(paper['id'].split('.')[0]) == 4:
                year_month = paper['id'].split('.')[0]
                year = int('20' + year_month[:2])
                if 1991 <= year <= 2025:
                    return year
        except Exception:
            pass
    
    return None

def has_cs_category(categories_str: str) -> bool:
    """Check if paper belongs to CS categories we're interested in."""
    categories = categories_str.split()
    return any(cat in CS_CATEGORIES for cat in categories)

def collect_cs_papers() -> pd.DataFrame:
    """Collect CS papers from recent 5 years."""
    cs_papers_recent = []
    metadata = get_metadata()

    for ind, paper_line in tqdm(enumerate(metadata), desc="Processing papers"):
        paper = json.loads(paper_line)
        
        # Extract year
        year = extract_year_from_paper(paper)
        
        # Filter by year and category
        if year and year in RECENT_YEARS and has_cs_category(paper['categories']):
            paper_data = {
                'id': paper['id'],
                'title': paper['title'],
                'abstract': paper['abstract'],
                'categories': paper['categories'],
                'year': year
            }
            cs_papers_recent.append(paper_data)

    print(f"Found {len(cs_papers_recent)} CS papers from {min(RECENT_YEARS)}-{max(RECENT_YEARS)}")

    # Convert to DataFrame for easier analysis
    cs_df = pd.DataFrame(cs_papers_recent)
    if len(cs_df) > 0:
        print(f"Year distribution:")
        print(cs_df['year'].value_counts().sort_index())
    
    return cs_df

def visualize_paper_distribution(cs_df: pd.DataFrame) -> None:
    """Visualize the distribution of CS papers over recent years."""
    if len(cs_df) == 0:
        print("No data to visualize")
        return
        
    year_counts = cs_df['year'].value_counts().sort_index()
    
    # Create figure with subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Bar plot for year distribution
    bars = ax1.bar(year_counts.index, year_counts.values, 
                   color=sns.color_palette("viridis", len(year_counts)))
    ax1.set_title("Distribution of CS Papers (AI, CL, CV, ML) in Recent 5 Years", fontsize=14, fontweight='bold')
    ax1.set_xlabel("Year", fontsize=12)
    ax1.set_ylabel("Number of Papers", fontsize=12)
    ax1.grid(True, alpha=0.3)
    
    # Add value labels on bars
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontsize=10)
    
    # Category distribution - pie chart
    all_categories = []
    for cats in cs_df['categories']:
        for cat in cats.split():
            if cat in CS_CATEGORIES:
                all_categories.append(cat)
    
    cat_counts = pd.Series(all_categories).value_counts()
    
    # Create pie chart
    colors = sns.color_palette("Set2", len(cat_counts))
    wedges, texts, autotexts = ax2.pie(cat_counts.values, labels=cat_counts.index, 
                                       autopct='%1.1f%%', colors=colors, startangle=90)
    ax2.set_title("Distribution of CS Categories in Recent 5 Years", fontsize=14, fontweight='bold')
    
    # Enhance pie chart text
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'cs_papers_distribution.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # Additional detailed category breakdown
    fig, ax = plt.subplots(figsize=(10, 6))
    cat_counts.plot(kind='bar', ax=ax, color=sns.color_palette("muted", len(cat_counts)))
    ax.set_title("CS Category Distribution (Detailed)", fontsize=14, fontweight='bold')
    ax.set_xlabel("Category", fontsize=12)
    ax.set_ylabel("Number of Papers", fontsize=12)
    ax.tick_params(axis='x', rotation=45)
    ax.grid(True, alpha=0.3)
    
    # Add value labels
    for i, v in enumerate(cat_counts.values):
        ax.text(i, v + max(cat_counts.values) * 0.01, str(v), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUT_DIR, 'cs_category_detailed.png'), dpi=300, bbox_inches='tight')
    plt.close()

def load_qwen_model() -> Tuple[AutoModelForCausalLM, AutoTokenizer]:
    """Load Qwen2.5 model with proper error handling."""
    try:
        print("Loading Qwen2.5 model...")
        model_name = "Qwen/Qwen2.5-7B-Instruct"
        device = "cuda" if torch.cuda.is_available() else "cpu"

        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            trust_remote_code=True
        ).to(device)
        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        
        print("Model loaded successfully!")
        return model, tokenizer
    except Exception as e:
        print(f"Error loading model: {e}")
        raise

def parse_category_response(response: str) -> List[Tuple[int, str]]:
    """Parse LLM response to extract category numbers and new category names."""
    response = response.strip()
    categories = []
    
    # Split by comma to handle multiple categories
    parts = [part.strip() for part in response.split(',')]
    
    for part in parts:
        if part.startswith('NEW:'):
            # Extract new category name
            new_cat_name = part[4:].strip()
            if new_cat_name:
                categories.append((0, new_cat_name))
        else:
            # Extract existing category numbers
            numbers = re.findall(r'\d+', part)
            for num_str in numbers:
                num = int(num_str)
                if 1 <= num <= 9:
                    categories.append((num, None))
    
    return categories

def analyze_paper_idea_source(title: str, abstract: str, model: AutoModelForCausalLM, tokenizer: AutoTokenizer) -> str:
    """Analyze a paper's idea source using Qwen2.5."""
    idea_analysis_prompt = """You are analyzing a computer science research paper from arXiv (limited to cs.AI, cs.CL, cs.CV, cs.ML). Your job is to understand **how the authors came up with the research idea** — that is, to identify the **creative or methodological origin** of the idea, based on evidence in the paper abstract.

Choose one or more of the following categories that best describe the paper's idea origin:

1. **Domain Adaptation**: The method was originally developed for a different domain or task and is adapted here.
2. **Method Combination**: The idea is formed by combining two or more existing methods.
3. **Problem Reframing**: A known problem is reinterpreted or formalized in a novel way.
4. **Gap Filling / Limit Solving**: The paper addresses a known shortcoming or limitation in prior work.
5. **New Benchmark / Setting**: The novelty lies in creating a new evaluation task or setting.
6. **Architectural Modification**: The work involves a minor but impactful change to an existing architecture.
7. **Scalability Extension**: The main idea is to scale up an existing method (e.g., in data, model size, context length).
8. **Emergent Observation**: The idea came from an unexpected observation or empirical anomaly.
9. **Theoretical Generalization**: Extends theory or unifies prior frameworks.

**If none of the above categories fit well, create a new category name that describes the idea source.**

Your output format:
- If using existing categories: Only the numbers separated by commas (e.g., "2,4" or "1" or "3,6,9")
- If creating new category: "NEW: [Category Name]" (e.g., "NEW: Data Augmentation Innovation" or "NEW: Hardware-Software Co-design")
- If mixing existing and new: "2,4,NEW: [Category Name]"

Do not include any explanation or additional text beyond the category specification.

Now analyze the following paper:

Title: {title}
Abstract: {abstract}
"""
    
    prompt = idea_analysis_prompt.format(title=title, abstract=abstract)
    
    messages = [
        {"role": "system", "content": "You are a research paper analyzer. Follow the instructions precisely."},
        {"role": "user", "content": prompt}
    ]
    
    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )
    
    model_inputs = tokenizer([text], return_tensors="pt").to(model.device)
    
    with torch.no_grad():
        generated_ids = model.generate(
            **model_inputs,
            max_new_tokens=100,
            temperature=0.1,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    generated_ids = [
        output_ids[len(input_ids):] for input_ids, output_ids in zip(model_inputs.input_ids, generated_ids)
    ]
    
    response = tokenizer.batch_decode(generated_ids, skip_special_tokens=True)[0]
    return response.strip()

def analyze_idea_sources(cs_df: pd.DataFrame, model: AutoModelForCausalLM, tokenizer: AutoTokenizer) -> pd.DataFrame:
    """Analyze idea sources for papers using the LLM."""
    sample_size = 1000000
    sample_papers = cs_df.sample(n=sample_size, random_state=42) if len(cs_df) > sample_size else cs_df

    idea_sources = []
    category_names = {
        1: "Domain Adaptation",
        2: "Method Combination", 
        3: "Problem Reframing",
        4: "Gap Filling / Limit Solving",
        5: "New Benchmark / Setting",
        6: "Architectural Modification",
        7: "Scalability Extension",
        8: "Emergent Observation",
        9: "Theoretical Generalization"
    }

    # Track new categories discovered by the LLM
    new_categories = {}
    next_new_category_num = 100

    print(f"Analyzing idea sources for {len(sample_papers)} papers...")

    for idx, (_, paper) in enumerate(tqdm(sample_papers.iterrows(), total=len(sample_papers))):
        try:
            # Clean title and abstract
            title = paper['title'].replace('\n', ' ').strip()
            abstract = paper['abstract'].replace('\n', ' ').strip()
            
            # Get analysis from model
            response = analyze_paper_idea_source(title, abstract, model, tokenizer)
            
            try:
                parsed_categories = parse_category_response(response)
                
                if parsed_categories:
                    for cat_num, new_cat_name in parsed_categories:
                        if cat_num == 0 and new_cat_name:
                            # Handle new category
                            if new_cat_name not in new_categories:
                                new_categories[new_cat_name] = next_new_category_num
                                category_names[next_new_category_num] = new_cat_name
                                next_new_category_num += 1
                            
                            final_cat_num = new_categories[new_cat_name]
                            final_cat_name = new_cat_name
                        elif cat_num > 0:
                            # Handle existing category
                            final_cat_num = cat_num
                            final_cat_name = category_names[cat_num]
                        else:
                            continue
                        
                        idea_sources.append({
                            'paper_id': paper['id'],
                            'year': paper['year'],
                            'category_num': final_cat_num,
                            'category_name': final_cat_name,
                            'is_new_category': cat_num == 0,
                            'raw_response': response,
                            'title': title[:100] + '...' if len(title) > 100 else title
                        })
                else:
                    # If no valid categories found, mark as unknown
                    idea_sources.append({
                        'paper_id': paper['id'],
                        'year': paper['year'],
                        'category_num': -1,
                        'category_name': 'Unknown/Parse Error',
                        'is_new_category': False,
                        'raw_response': response,
                        'title': title[:100] + '...' if len(title) > 100 else title
                    })
                    
            except Exception as e:
                print(f"Error parsing response for paper {paper['id']}: {e}")
                continue
                
        except Exception as e:
            print(f"Error analyzing paper {paper['id']}: {e}")
            continue
        
        # Clean up GPU memory periodically
        if idx % 20 == 0 and torch.cuda.is_available():
            torch.cuda.empty_cache()

    print(f"Analysis complete! Found {len(idea_sources)} idea source classifications.")
    print(f"Discovered {len(new_categories)} new categories:")
    for new_cat, cat_num in new_categories.items():
        print(f"  {cat_num}. {new_cat}")

    # Convert to DataFrame
    idea_df = pd.DataFrame(idea_sources)
    if len(idea_df) > 0:
        print("\nIdea Source Categories Distribution:")
        print(idea_df['category_name'].value_counts())
        
        print(f"\nBreakdown by category type:")
        existing_cats = idea_df[~idea_df['is_new_category']]
        new_cats = idea_df[idea_df['is_new_category']]
        print(f"Existing categories: {len(existing_cats)} ({len(existing_cats)/len(idea_df)*100:.1f}%)")
        print(f"New categories: {len(new_cats)} ({len(new_cats)/len(idea_df)*100:.1f}%)")
    
    return idea_df

def visualize_idea_categories(idea_df: pd.DataFrame) -> None:
    """Visualize the distribution of Idea Source Categories."""
    if len(idea_df) == 0:
        print("No idea source data available for visualization.")
        return
        
    # Overall distribution
    cat_counts = idea_df['category_name'].value_counts()
    
    # Separate existing and new categories for better visualization
    existing_cat_counts = idea_df[~idea_df['is_new_category']]['category_name'].value_counts()
    new_cat_counts = idea_df[idea_df['is_new_category']]['category_name'].value_counts()
    
    # Create comprehensive visualization with GridSpec
    fig = plt.figure(figsize=(20, 16))
    gs = GridSpec(3, 2, figure=fig, hspace=0.3, wspace=0.2)
    
    # 1. Pie chart of overall distribution
    ax1 = fig.add_subplot(gs[0, 0])
    colors = sns.color_palette("Set3", len(cat_counts[:10]))
    wedges, texts, autotexts = ax1.pie(cat_counts[:10].values, labels=cat_counts[:10].index, 
                                       autopct='%1.1f%%', colors=colors, startangle=90)
    ax1.set_title("Overall Distribution (Top 10)", fontsize=14, fontweight='bold')
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontweight('bold')
        autotext.set_fontsize(8)
    for text in texts:
        text.set_fontsize(8)
    
    # 2. Existing vs New categories comparison
    ax2 = fig.add_subplot(gs[0, 1])
    comparison_data = ['Existing Categories', 'New Categories']
    comparison_values = [len(existing_cat_counts), len(new_cat_counts)]
    bars = ax2.bar(comparison_data, comparison_values, 
                   color=['#2E8B57', '#FF6347'], alpha=0.8)
    ax2.set_title("Existing vs New Categories", fontsize=14, fontweight='bold')
    ax2.set_ylabel("Count", fontsize=12)
    
    # Add value labels
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}', ha='center', va='bottom', fontweight='bold')
    
    # 3. Top existing categories
    ax3 = fig.add_subplot(gs[1, 0])
    if len(existing_cat_counts) > 0:
        top_existing = existing_cat_counts.head(5)
        bars = ax3.barh(range(len(top_existing)), top_existing.values, 
                        color=sns.color_palette("Blues_r", len(top_existing)))
        ax3.set_yticks(range(len(top_existing)))
        ax3.set_yticklabels(top_existing.index, fontsize=10)
        ax3.set_title("Top Existing Categories", fontsize=14, fontweight='bold')
        ax3.set_xlabel("Count", fontsize=12)
        ax3.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, v in enumerate(top_existing.values):
            ax3.text(v + max(top_existing.values) * 0.01, i, str(v), 
                    va='center', ha='left', fontweight='bold')
    
    # 4. Top new categories
    ax4 = fig.add_subplot(gs[1, 1])
    if len(new_cat_counts) > 0:
        top_new = new_cat_counts.head(5)
        bars = ax4.barh(range(len(top_new)), top_new.values, 
                        color=sns.color_palette("Reds_r", len(top_new)))
        ax4.set_yticks(range(len(top_new)))
        ax4.set_yticklabels(top_new.index, fontsize=10)
        ax4.set_title("Top New Categories", fontsize=14, fontweight='bold')
        ax4.set_xlabel("Count", fontsize=12)
        ax4.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, v in enumerate(top_new.values):
            ax4.text(v + max(top_new.values) * 0.01, i, str(v), 
                    va='center', ha='left', fontweight='bold')
    else:
        ax4.text(0.5, 0.5, 'No New Categories Found', 
                ha='center', va='center', transform=ax4.transAxes, fontsize=12)
        ax4.set_title("Top New Categories", fontsize=14, fontweight='bold')
    
    # 5. Category trends over time
    ax5 = fig.add_subplot(gs[2, 0])
    colors = sns.color_palette("tab10", 3)
    for i, cat in enumerate(cat_counts.index[:3]):
        cat_by_year = idea_df[idea_df['category_name'] == cat].groupby('year').size()
        ax5.plot(cat_by_year.index, cat_by_year.values, 
                marker='o', linewidth=2, label=cat, color=colors[i])
    
    ax5.set_title("Category Trends Over Time", fontsize=14, fontweight='bold')
    ax5.set_xlabel("Year", fontsize=12)
    ax5.set_ylabel("Count", fontsize=12)
    ax5.legend(fontsize=10)
    ax5.grid(True, alpha=0.3)
    
    # 6. Overall category distribution bar chart
    ax6 = fig.add_subplot(gs[2, 1])
    top_cats = cat_counts.head(8)
    bars = ax6.bar(range(len(top_cats)), top_cats.values, 
                   color=sns.color_palette("viridis", len(top_cats)))
    ax6.set_xticks(range(len(top_cats)))
    ax6.set_xticklabels([cat[:20] + '...' if len(cat) > 20 else cat 
                        for cat in top_cats.index], rotation=45, ha='right')
    ax6.set_title("Top Categories Distribution", fontsize=14, fontweight='bold')
    ax6.set_ylabel("Count", fontsize=12)
    ax6.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for i, v in enumerate(top_cats.values):
        ax6.text(i, v + max(top_cats.values) * 0.01, str(v), 
                ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    plt.suptitle("Enhanced Idea Source Categories Analysis for CS Papers (2021-2025)", 
                fontsize=16, fontweight='bold', y=0.95)
    plt.savefig(os.path.join(OUTPUT_DIR, 'idea_source_analysis.png'), dpi=300, bbox_inches='tight')
    plt.close()
    
    # Create heatmap for category distribution by year
    if len(idea_df) > 1:
        pivot_data = idea_df.groupby(['year', 'category_name']).size().unstack(fill_value=0)
        if len(pivot_data.columns) > 1:
            plt.figure(figsize=(15, 8))
            sns.heatmap(pivot_data.T, annot=True, fmt='d', cmap='YlOrRd', 
                       cbar_kws={'label': 'Number of Papers'})
            plt.title("Category Distribution by Year Heatmap", fontsize=16, fontweight='bold')
            plt.xlabel("Year", fontsize=12)
            plt.ylabel("Category", fontsize=12)
            plt.xticks(rotation=0)
            plt.yticks(rotation=0)
            plt.tight_layout()
            plt.savefig(os.path.join(OUTPUT_DIR, 'category_heatmap.png'), dpi=300, bbox_inches='tight')
            plt.close()

def save_results(idea_df: pd.DataFrame) -> None:
    """Save analysis results to files."""
    if len(idea_df) == 0:
        print("No data to save")
        return
        
    # Export results for further analysis
    idea_df.to_csv('/data/wangshu/wangshu_code/IdeaDog/idea_source_analysis_results.csv', index=False)
    
    # Create category summary
    category_names = {
        1: "Domain Adaptation",
        2: "Method Combination", 
        3: "Problem Reframing",
        4: "Gap Filling / Limit Solving",
        5: "New Benchmark / Setting",
        6: "Architectural Modification",
        7: "Scalability Extension",
        8: "Emergent Observation",
        9: "Theoretical Generalization"
    }
    
    new_categories = {}
    for _, row in idea_df.iterrows():
        if row['is_new_category'] and row['category_name'] not in new_categories:
            new_categories[row['category_name']] = row['category_num']
    
    all_categories_summary = {
        'existing_categories': {num: name for num, name in category_names.items() if num < 100},
        'new_categories': {num: name for name, num in new_categories.items()},
        'category_distribution': idea_df['category_name'].value_counts().to_dict(),
        'new_category_examples': {}
    }
    
    # Add examples for new categories
    for new_cat in new_categories.keys():
        examples = idea_df[idea_df['category_name'] == new_cat][['title', 'raw_response']].head(2)
        all_categories_summary['new_category_examples'][new_cat] = examples.to_dict('records')
    
    with open('/data/wangshu/wangshu_code/IdeaDog/category_summary.json', 'w') as f:
        json.dump(all_categories_summary, f, indent=2, ensure_ascii=False)
    
    print(f"\nResults saved to:")
    print(f"- idea_source_analysis_results.csv")
    print(f"- category_summary.json")
    print(f"- Figures saved to: {OUTPUT_DIR}")

def main():
    """Main execution function."""
    print("Starting arXiv metadata analysis...")
    
    # Step 1: Collect CS papers
    print("\n1. Collecting CS papers...")
    cs_df = collect_cs_papers()
    
    # Step 2: Visualize paper distribution
    print("\n2. Creating paper distribution visualizations...")
    visualize_paper_distribution(cs_df)
    
    # Step 3: Load model for idea analysis
    print("\n3. Loading Qwen2.5 model...")
    model, tokenizer = load_qwen_model()
    
    # Step 4: Analyze idea sources
    print("\n4. Analyzing idea sources...")
    idea_df = analyze_idea_sources(cs_df, model, tokenizer)
    
    # Step 5: Visualize idea categories
    print("\n5. Creating idea category visualizations...")
    visualize_idea_categories(idea_df)
    
    # Step 6: Save results
    print("\n6. Saving results...")
    save_results(idea_df)
    
    print("\nAnalysis complete!")

if __name__ == "__main__":
    main()

