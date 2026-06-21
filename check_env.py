#!/usr/bin/env python3
import sys, os
from pathlib import Path
from dotenv import load_dotenv

def check_python_version():
    version = sys.version_info
    if version.major == 3 and version.minor >= 10:
        print(f"✅ Python版本: {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python版本过低: {version.major}.{version.minor}，需要3.10+")
        return False

def check_packages():
    required = {'requests': 'Requests', 'dotenv': 'Python-Dotenv'}
    all_ok = True
    for module, name in required.items():
        try:
            __import__(module)
            print(f"✅ {name}: 已安装")
        except ImportError:
            print(f"❌ {name}: 未安装")
            all_ok = False
    return all_ok

def check_api_keys():
    load_dotenv()
    keys = {'DASHSCOPE_API_KEY': '通义千问', 'DEEPSEEK_API_KEY': 'DeepSeek', 'ZHIPU_API_KEY': '智谱AI'}
    all_ok = True
    for key, name in keys.items():
        value = os.getenv(key)
        if value and not value.startswith('your_') and len(value) > 10:
            masked = value[:8] + '****' + value[-4:] if len(value) > 12 else '****'
            print(f"✅ {name}: 已配置 ({masked})")
        else:
            print(f"❌ {name}: 未配置或格式错误")
            all_ok = False
    return all_ok

def check_project_structure():
    required_dirs = ['backend', 'frontend', 'docs', 'docker', 'tests']
    all_ok = True
    for dir_name in required_dirs:
        if Path(dir_name).exists():
            print(f"✅ 目录 {dir_name}/: 存在")
        else:
            print(f"❌ 目录 {dir_name}/: 不存在")
            all_ok = False
    return all_ok

def main():
    print("=" * 50)
    print("🚀 教育AI Agent项目 - 环境验证")
    print("=" * 50)
    checks = [("Python版本", check_python_version), ("核心依赖包", check_packages), ("API密钥配置", check_api_keys), ("项目结构", check_project_structure)]
    results = []
    for name, check_func in checks:
        print(f"\n📋 {name}:")
        print("-" * 30)
        results.append(check_func())
    print("\n" + "=" * 50)
    if all(results):
        print("🎉 所有检查通过！环境已就绪，可以开始第一周学习。")
    else:
        print("⚠️ 部分检查未通过，请根据上方提示修复。")
        sys.exit(1)

if __name__ == "__main__":
    main()
