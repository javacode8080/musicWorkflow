"""
LLM客户端工具

封装大语言模型调用接口
"""

from typing import List, Dict, Any, Optional
from langchain_core.messages import SystemMessage, HumanMessage
from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context


def create_llm_client(ctx: Optional[Context] = None) -> LLMClient:
    """
    创建LLM客户端
    
    Args:
        ctx: 上下文对象，用于请求追踪
        
    Returns:
        LLMClient实例
    """
    if ctx is None:
        from coze_coding_utils.runtime_ctx.context import new_context
        ctx = new_context(method="llm.chat")
    
    return LLMClient(ctx=ctx)


def chat(
    messages: List[Dict[str, str]],
    model: str = "doubao-seed-1-8-251228",
    temperature: float = 0.0,
    top_p: float = 0.7,
    max_completion_tokens: int = 2000,
    thinking: str = "disabled",
    ctx: Optional[Context] = None,
    **kwargs  # 忽略不支持的参数
) -> Any:
    """
    调用大语言模型进行对话
    
    Args:
        messages: 对话消息列表，包含role和content
        model: 模型名称
        temperature: 温度参数
        top_p: top_p参数
        max_completion_tokens: 最大生成token数
        thinking: 思考模式
        ctx: 上下文对象
        **kwargs: 支持额外的配置参数
        
    Returns:
        模型响应
    """
    client = create_llm_client(ctx)
    
    # 转换消息格式
    langchain_messages = []
    for msg in messages:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        
        if role == "system":
            langchain_messages.append(SystemMessage(content=content))
        else:
            langchain_messages.append(HumanMessage(content=content))
    
    # 构建调用参数，只包含 invoke 方法支持的参数
    invoke_kwargs = {
        "messages": langchain_messages,
        "model": model,
        "temperature": temperature,
        "top_p": top_p,
        "max_completion_tokens": max_completion_tokens,
        "thinking": thinking
    }
    
    # 处理额外支持的参数
    if "frequency_penalty" in kwargs:
        invoke_kwargs["frequency_penalty"] = kwargs["frequency_penalty"]
    if "max_tokens" in kwargs:
        invoke_kwargs["max_tokens"] = kwargs["max_tokens"]
    if "caching" in kwargs:
        invoke_kwargs["caching"] = kwargs["caching"]
    
    response = client.invoke(**invoke_kwargs)
    
    return response
