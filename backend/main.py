"""FastAPI应用入口"""

import sys
from pathlib import Path
# 将项目根目录添加到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from fastapi.responses import StreamingResponse
from backend.core.model_client import chat, ModelClientFactory, ModelRegistry

# 创建FastAPI应用
app = FastAPI(
    title="教育AI Agent API",
    description="少儿编程教育AI系统后端API",
    version="0.1.0"
)

# 配置CORS（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============ 数据模型 ============

class ChatRequest(BaseModel):
    """对话请求模型"""
    model: str = "qwen"                    # 模型名称: qwen/deepseek/zhipu
    message: str                           # 用户消息
    system_prompt: Optional[str] = None    # 系统提示词


class ChatResponse(BaseModel):
    """对话响应模型"""
    model: str
    response: str
    status: str


class ModelInfo(BaseModel):
    """模型信息"""
    name: str
    model_id: str
    available: bool


# ============ API路由 ============

@app.get("/")
async def root():
    """根路径 - 服务状态检查"""
    return {
        "status": "running",
        "service": "教育AI Agent API",
        "version": "0.1.0"
    }


@app.get("/health")
async def health_check():
    """健康检查接口"""
    # 验证模型密钥配置
    key_status = ModelRegistry.validate_keys()
    return {
        "status": "healthy",
        "models": key_status
    }


@app.get("/models", response_model=list[ModelInfo])
async def list_models():
    """获取可用模型列表"""
    models = []
    key_status = ModelRegistry.validate_keys()
    
    for key, config in ModelRegistry.get_all_models().items():
        models.append(ModelInfo(
            name=config.name,
            model_id=config.model_id,
            available=key_status.get(key, False)
        ))
    
    return models


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """单轮对话接口"""
    try:
        # 验证模型是否存在
        if request.model not in ModelClientFactory.list_models():
            raise HTTPException(
                status_code=400,
                detail=f"未知模型: {request.model}。可用模型: {ModelClientFactory.list_models()}"
            )
        
        # 调用模型
        response = chat(
            model_name=request.model,
            message=request.message,
            system_prompt=request.system_prompt
        )
        
        return ChatResponse(
            model=request.model,
            response=response,
            status="success"
        )
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"模型调用失败: {str(e)}")

# ============ SSE路由代码 ============
class ChatStreamRequest(BaseModel):
    """流式对话请求模型"""
    model: str = "qwen"
    message: str
    system_prompt: Optional[str] = None


@app.post("/chat/stream")
async def chat_stream_endpoint(request: ChatStreamRequest):
    """流式对话接口（SSE）"""
    try:
        if request.model not in ModelClientFactory.list_models():
            raise HTTPException(
                status_code=400,
                detail=f"未知模型: {request.model}"
            )
        
        client = ModelClientFactory.create(request.model)
        
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.message})
        
        def generate():
            """生成 SSE 流"""
            try:
                for chunk in client.chat(messages, stream=True):
                    if chunk:
                        yield f"data: {chunk}\n\n"
                yield "data: [DONE]\n\n"
            except Exception as e:
                yield f"data: [ERROR] {str(e)}\n\n"
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "X-Accel-Buffering": "no"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ 启动入口 ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)