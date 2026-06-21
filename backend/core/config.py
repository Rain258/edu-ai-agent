"""模型配置模块 - 管理所有模型API的配置信息"""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv
from pathlib import Path

possible_paths = [
    Path('D:/edu_ai_agent/.env'),  # 硬编码项目路径
    Path(__file__).parent.parent.parent / '.env',  # 相对路径
    Path('.env').absolute(),  # 当前工作目录
]


env_loaded = False
for env_path in possible_paths:
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
        env_loaded = True
        break

if not env_loaded:
    print("警告: 未找到 .env 文件，将使用系统环境变量")

# 加载环境变量
# 强制从项目根目录加载 .env
env_path = Path(__file__).parent.parent.parent / '.env'
load_dotenv(dotenv_path=env_path)





@dataclass
class ModelConfig:
    """模型配置数据类"""
    name: str                          # 模型名称（用于显示）
    api_key: str                       # API密钥
    base_url: str                      # API基础URL
    model_id: str                      # 模型ID（调用时使用的标识）
    max_tokens: int = 2048             # 最大生成token数
    temperature: float = 0.7             # 温度参数（创造性程度）


class ModelRegistry:
    """模型注册表 - 统一管理所有模型配置"""
    
    # 通义千问配置
    QWEN_TURBO = ModelConfig(
        name="通义千问-Turbo",
        api_key=os.getenv("DASHSCOPE_API_KEY", ""),
        base_url="https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation",
        model_id="qwen-turbo",
        max_tokens=2048,
        temperature=0.7
    )
    
    # DeepSeek配置
    DEEPSEEK_FLASH = ModelConfig(
        name="DeepSeek-Flash",
        api_key=os.getenv("DEEPSEEK_API_KEY", ""),
        base_url="https://api.deepseek.com/chat/completions",
        model_id="deepseek-v4-flash",
        max_tokens=2048,
        temperature=0.7
    )
    
    # 智谱AI配置
    GLM_FLASH = ModelConfig(
        name="智谱GLM-Flash",
        api_key=os.getenv("ZHIPU_API_KEY", ""),
        base_url="https://open.bigmodel.cn/api/paas/v4/chat/completions",
        model_id="glm-4.7-flash",
        max_tokens=2048,
        temperature=0.7
    )
    
    @classmethod
    def get_all_models(cls) -> dict[str, ModelConfig]:
        """获取所有可用模型配置"""
        return {
            "qwen": cls.QWEN_TURBO,
            "deepseek": cls.DEEPSEEK_FLASH,
            "zhipu": cls.GLM_FLASH,
        }
    
    @classmethod
    def get_model(cls, model_name: str) -> Optional[ModelConfig]:
        """根据名称获取模型配置"""
        return cls.get_all_models().get(model_name)
    
    @classmethod
    def validate_keys(cls) -> dict[str, bool]:
        """验证所有API密钥是否已配置"""
        results = {}
        for key, config in cls.get_all_models().items():
            is_valid = (
                config.api_key 
                and len(config.api_key) > 10 
                and not config.api_key.startswith("your_")
            )
            results[key] = is_valid
        return results


if __name__ == "__main__":

    print("=" * 50)
    print("🚀 模型配置验证")
    print("=" * 50)
    
    # 验证密钥
    validation = ModelRegistry.validate_keys()
    for model, is_valid in validation.items():
        status = "✅ 已配置" if is_valid else "❌ 未配置"
        config = ModelRegistry.get_model(model)
        print(f"{config.name}: {status}")
    
    print("\n📋 可用模型列表:")
    for key, config in ModelRegistry.get_all_models().items():
        print(f"  - {key}: {config.name} (模型ID: {config.model_id})")