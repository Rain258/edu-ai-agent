"""统一模型客户端 - 封装多模型API调用"""

import json
import requests
from typing import Iterator, Optional
from abc import ABC, abstractmethod

from backend.core.config import ModelConfig, ModelRegistry


class BaseModelClient(ABC):
    """模型客户端抽象基类"""
    
    def __init__(self, config: ModelConfig):
        self.config = config
        self._validate_key()
    
    def _validate_key(self):
        """验证API密钥"""
        if not self.config.api_key or len(self.config.api_key) < 10:
            raise ValueError(f"[{self.config.name}] API密钥未配置或无效")
    
    @abstractmethod
    def chat(self, messages: list[dict], stream: bool = False) -> str | Iterator[str]:
        """发送对话请求"""
        pass
    
    @abstractmethod
    def _build_request_body(self, messages: list[dict], stream: bool) -> dict:
        """构建请求体（各模型格式不同）"""
        pass
    
    def _build_headers(self) -> dict:
        """构建请求头"""
        return {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json"
        }


class QwenClient(BaseModelClient):
    """通义千问客户端"""
    
    def _build_request_body(self, messages: list[dict], stream: bool) -> dict:
        """通义千问请求格式"""
        return {
            "model": self.config.model_id,
            "input": {
                "messages": messages
            },
            "parameters": {
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature,
                "result_format": "message"
            }
        }
    
    def chat(self, messages: list[dict], stream: bool = False) -> str | Iterator[str]:
        """调用通义千问API"""
        headers = self._build_headers()
        body = self._build_request_body(messages, stream)

        if stream:
            return self._chat_stream(headers,body)
        
        response = requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60
        )
        response.raise_for_status()
        
        data = response.json()
        
        # 通义千问返回格式: data["output"]["choices"][0]["message"]["content"]
        if "output" in data and "choices" in data["output"]:
            return data["output"]["choices"][0]["message"]["content"]
        elif "output" in data and "text" in data["output"]:
            return data["output"]["text"]
        else:
            raise RuntimeError(f"Unexpected response format: {json.dumps(data, ensure_ascii=False)[:200]}")
        
    def _chat_stream(self,headers:dict,body:dict)->Iterator[str]:
        response=requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60,
            stream=True
        )
        response.raise_for_status()
        for line in response.iter_lines():
            if line:
                line=line.decode("utf-8")
                if line.startswith("data:"):
                    data_str=line[5:].strip()
                    if data_str=="[DONE]":
                        break
                    try:
                        data=json.loads(data_str)
                        if 'output' in data and 'choices' in data['output']:
                            choice=data['output']['choices'][0]
                            if 'message' in choice and 'content' in choice['message']:
                                yield choice['message']['content']
                    except json.JSONDecodeError:
                        continue

class DeepSeekClient(BaseModelClient):
    """DeepSeek客户端(OpenAI兼容格式)"""
    
    def _build_request_body(self, messages: list[dict], stream: bool) -> dict:
        """DeepSeek/OpenAI请求格式"""
        return {
            "model": self.config.model_id,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "stream": stream
        }
    
    def chat(self, messages: list[dict], stream: bool = False) -> str | Iterator[str]:
        """调用DeepSeek API"""
        headers = self._build_headers()
        body = self._build_request_body(messages, stream)
        
        if stream:
            return self._chat_stream(messages, headers, body)
        
        response = requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60
        )
        response.raise_for_status()
        
        data = response.json()
        return data["choices"][0]["message"]["content"]
    
    def _chat_stream(self, messages: list[dict], headers: dict, body: dict) -> Iterator[str]:
        """流式输出"""
        body["stream"] = True
        response = requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60,
            stream=True
        )
        response.raise_for_status()
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data_str = line[6:]
                    if data_str == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if 'choices' in data and len(data['choices']) > 0:
                            delta = data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                yield delta['content']
                    except json.JSONDecodeError:
                        continue


class ZhipuClient(BaseModelClient):
    """智谱AI客户端（OpenAI兼容格式）"""
    
    def _build_request_body(self, messages: list[dict], stream: bool) -> dict:
        """智谱AI请求格式"""
        return {
            "model": self.config.model_id,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
            "stream": stream
        }
    
    def chat(self, messages: list[dict], stream: bool = False) -> str | Iterator[str]:
        """调用智谱AI API"""
        headers = self._build_headers()
        body = self._build_request_body(messages, stream)

        if stream:
            return self._chat_stream(headers, body)

        response = requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60
        )
        response.raise_for_status()
        
        data = response.json()
        return data["choices"][0]["message"]["content"]
    
    def _chat_stream(self, headers: dict, body: dict) -> Iterator[str]:
        """智谱AI流式输出"""
        body["stream"] = True
        response = requests.post(
            self.config.base_url,
            headers=headers,
            json=body,
            timeout=60,
            stream=True
        )
        response.raise_for_status()
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data:'):
                    data_str = line[5:].strip()
                    if data_str == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if 'choices' in data and len(data['choices']) > 0:
                            delta = data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                yield delta['content']
                    except json.JSONDecodeError:
                        continue


class ModelClientFactory:
    """模型客户端工厂 - 根据名称创建对应客户端"""
    
    _clients = {
        "qwen": QwenClient,
        "deepseek": DeepSeekClient,
        "zhipu": ZhipuClient,
    }
    
    @classmethod
    def create(cls, model_name: str) -> BaseModelClient:
        """创建模型客户端"""
        config = ModelRegistry.get_model(model_name)
        if not config:
            raise ValueError(f"未知模型: {model_name}。可用模型: {list(cls._clients.keys())}")
        
        client_class = cls._clients[model_name]
        return client_class(config)
    
    @classmethod
    def list_models(cls) -> list[str]:
        """列出所有可用模型"""
        return list(cls._clients.keys())


# ============ 便捷函数 ============

def chat(model_name: str, message: str, system_prompt: Optional[str] = None) -> str:
    """单轮对话便捷函数"""
    client = ModelClientFactory.create(model_name)
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": message})
    
    return client.chat(messages)


def chat_with_history(model_name: str, messages: list[dict]) -> str:
    """多轮对话便捷函数"""
    client = ModelClientFactory.create(model_name)
    return client.chat(messages)


if __name__ == "__main__":

    print("=" * 60)
    print("🚀 多模型统一调度客户端测试")
    print("=" * 60)
    
    # 测试问题
    test_question = "用一句话解释什么是Python编程语言？"
    
    # 测试所有模型
    for model_key in ModelClientFactory.list_models():
        config = ModelRegistry.get_model(model_key)
        print(f"\n🤖 测试模型: {config.name}")
        print("-" * 40)
        
        try:
            response = chat(
                model_name=model_key,
                message=test_question,
                system_prompt="你是一个简洁的编程助手，用中文回答。"
            )
            print(f"✅ 回复: {response}")
        except Exception as e:
            print(f"❌ 错误: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 测试完成！")