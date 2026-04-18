#!/usr/bin/env python3
"""
Hermes 技能批量翻译脚本
用于自动化翻译多个技能文件
"""

import os
import sys
import subprocess
import json
from pathlib import Path

# 配置
HERMES_AGENT_DIR = "/tmp/hermes-agent"
TRANSLATION_DIR = "/tmp/hermes-hanhua"
SKILLS_DIR = os.path.join(HERMES_AGENT_DIR, "skills")
OUTPUT_DIR = os.path.join(TRANSLATION_DIR, "prompts", "skills")

# 技能分类优先级
PRIORITY_CATEGORIES = [
    "software-development",  # 高优先级：软件开发
    "github",               # 高优先级：GitHub集成
    "devops",               # 高优先级：DevOps
    "productivity",         # 中优先级：生产力
    "research",             # 中优先级：研究
    "mlops",                # 中优先级：MLOps
    "creative",             # 低优先级：创意
    "media",                # 低优先级：媒体
    "gaming",               # 低优先级：游戏
]

def get_skill_count():
    """统计技能数量"""
    count = 0
    for root, dirs, files in os.walk(SKILLS_DIR):
        if "SKILL.md" in files:
            count += 1
    return count

def list_skills_by_category():
    """按分类列出所有技能"""
    skills_by_category = {}
    
    for category in os.listdir(SKILLS_DIR):
        category_path = os.path.join(SKILLS_DIR, category)
        if not os.path.isdir(category_path):
            continue
            
        skills = []
        for skill_dir in os.listdir(category_path):
            skill_path = os.path.join(category_path, skill_dir)
            skill_file = os.path.join(skill_path, "SKILL.md")
            
            if os.path.isdir(skill_path) and os.path.exists(skill_file):
                # 获取技能基本信息
                try:
                    with open(skill_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # 提取描述（简单方法）
                        lines = content.split('\n')
                        description = ""
                        for i, line in enumerate(lines):
                            if line.startswith("description:"):
                                description = line.replace("description:", "").strip().strip('"')
                                break
                except:
                    description = ""
                
                skills.append({
                    "name": skill_dir,
                    "path": skill_path,
                    "description": description,
                    "file": skill_file
                })
        
        if skills:
            skills_by_category[category] = skills
    
    return skills_by_category

def create_translation_task(skill_info):
    """创建翻译任务描述"""
    category = os.path.basename(os.path.dirname(skill_info["path"]))
    skill_name = skill_info["name"]
    
    task = f"""主人指令：将 Hermes 系统提示翻译成中文。

**当前任务**：翻译 `{skill_name}` 技能文件

**技能分类**：{category}
**技能描述**：{skill_info['description']}

**原文文件**：{skill_info['file']}

**翻译要求**：
1. **准确性**：忠实于原文含义，不随意增减内容
2. **自然性**：符合中文表达习惯，避免生硬直译
3. **一致性**：使用统一的术语翻译（参考术语对照表）
4. **专业性**：技术术语准确，符合行业惯例
5. **格式保留**：保留原有的Markdown格式、代码块、表格、列表等

**术语对照表位置**：{TRANSLATION_DIR}/terminology.md

**特殊处理**：
- 代码和命令：保持原样，不翻译
- 专有名词：保持原样（如Git、pytest、Hermes等）
- URL和路径：保持原样
- 变量名和函数名：保持原样
- 强调语气：保留原文中的强调语气（大写、加粗等）

**交付物**：
完整的中文翻译版本，保存为 `{OUTPUT_DIR}/{category}/{skill_name}/SKILL.md`

请确保翻译质量，遵循翻译指南。"""

    return task

def generate_translation_plan():
    """生成翻译计划"""
    print("=" * 60)
    print("Hermes 技能翻译计划")
    print("=" * 60)
    
    total_skills = get_skill_count()
    print(f"总技能数量: {total_skills}")
    print()
    
    skills_by_category = list_skills_by_category()
    
    # 按优先级排序
    sorted_categories = []
    for priority_cat in PRIORITY_CATEGORIES:
        if priority_cat in skills_by_category:
            sorted_categories.append(priority_cat)
    
    # 添加其他分类
    for category in skills_by_category:
        if category not in sorted_categories:
            sorted_categories.append(category)
    
    print("技能分类优先级：")
    for i, category in enumerate(sorted_categories, 1):
        count = len(skills_by_category[category])
        print(f"  {i:2d}. {category:25s} - {count:3d} 个技能")
    
    print()
    print("建议翻译顺序：")
    print("  1. 高优先级：软件开发、GitHub、DevOps")
    print("  2. 中优先级：生产力、研究、MLOps")
    print("  3. 低优先级：创意、媒体、游戏等")
    
    return skills_by_category, sorted_categories

def create_batch_scripts(skills_by_category, sorted_categories):
    """创建批量翻译脚本"""
    scripts_dir = os.path.join(TRANSLATION_DIR, "scripts")
    os.makedirs(scripts_dir, exist_ok=True)
    
    # 创建主控制脚本
    main_script = os.path.join(scripts_dir, "translate_all.sh")
    with open(main_script, 'w', encoding='utf-8') as f:
        f.write("#!/bin/bash\n")
        f.write("# Hermes 技能批量翻译主脚本\n")
        f.write("# 按优先级顺序翻译所有技能\n")
        f.write("\n")
        f.write("echo '开始 Hermes 技能批量翻译...'\n")
        f.write(f"cd {TRANSLATION_DIR}\n")
        f.write("\n")
        
        for category in sorted_categories:
            category_script = f"translate_{category}.sh"
            f.write(f"echo '翻译 {category} 分类...'\n")
            f.write(f"bash scripts/{category_script}\n")
            f.write("echo ''\n")
        
        f.write("echo '批量翻译完成！'\n")
    
    os.chmod(main_script, 0o755)
    
    # 为每个分类创建脚本
    for category in sorted_categories:
        skills = skills_by_category[category]
        category_script = os.path.join(scripts_dir, f"translate_{category}.sh")
        
        with open(category_script, 'w', encoding='utf-8') as f:
            f.write("#!/bin/bash\n")
            f.write(f"# {category} 分类技能翻译脚本\n")
            f.write("\n")
            f.write(f"echo '开始翻译 {category} 分类技能...'\n")
            f.write(f"cd {TRANSLATION_DIR}\n")
            f.write("\n")
            
            for skill in skills:
                skill_name = skill["name"]
                skill_dir = os.path.join(OUTPUT_DIR, category, skill_name)
                
                f.write(f"echo '翻译 {skill_name}...'\n")
                f.write(f"mkdir -p {skill_dir}\n")
                f.write(f"# TODO: 调用翻译API或手动翻译\n")
                f.write(f"# cp translations/chinese/{skill_name}.md {skill_dir}/SKILL.md\n")
                f.write(f"echo '  {skill_name} 完成'\n")
                f.write("\n")
            
            f.write(f"echo '{category} 分类翻译完成！'\n")
        
        os.chmod(category_script, 0o755)
    
    print(f"批量脚本已生成到: {scripts_dir}/")
    print(f"主脚本: {main_script}")

def main():
    """主函数"""
    print("Hermes 技能批量翻译工具")
    print("=" * 40)
    
    # 检查目录
    if not os.path.exists(SKILLS_DIR):
        print(f"错误: Hermes Agent 目录不存在: {SKILLS_DIR}")
        print("请先运行: git clone https://github.com/NousResearch/hermes-agent.git /tmp/hermes-agent")
        return 1
    
    if not os.path.exists(TRANSLATION_DIR):
        print(f"错误: 翻译项目目录不存在: {TRANSLATION_DIR}")
        return 1
    
    # 生成翻译计划
    skills_by_category, sorted_categories = generate_translation_plan()
    
    print()
    print("=" * 60)
    print("下一步行动：")
    print("1. 查看翻译计划，确定优先级")
    print("2. 使用天工代理逐个翻译技能")
    print("3. 遵循翻译指南确保质量")
    print("4. 定期提交翻译成果")
    print("=" * 60)
    
    # 创建批量脚本
    create_batch_scripts(skills_by_category, sorted_categories)
    
    # 显示第一个待翻译技能
    if sorted_categories:
        first_category = sorted_categories[0]
        if first_category in skills_by_category and skills_by_category[first_category]:
            first_skill = skills_by_category[first_category][0]
            print()
            print("第一个建议翻译的技能：")
            print(f"  分类: {first_category}")
            print(f"  名称: {first_skill['name']}")
            print(f"  描述: {first_skill['description']}")
            print()
            print("翻译任务示例：")
            print("-" * 40)
            print(create_translation_task(first_skill))
            print("-" * 40)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
