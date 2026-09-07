#!/usr/bin/env python3
"""
测试 DeepSeek API 是否有效
"""

import asyncio
import aiohttp
import json

async def test_deepseek_api():
    """测试 DeepSeek API 连接"""
    api_key = "sk-b318d0a4aa7a4ee3bb562a2d53259911"
    model = "deepseek-chat"
    base_url = "https://api.deepseek.com/v1/chat/completions"
    
    messages = [
        {
            "role": "system",
            "content": "你是一个助手"
        },
        {
            "role": "user",
            "content": "Hello, test"
        }
    ]
    
    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.3
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                base_url,
                headers={"Authorization": f"Bearer {api_key}"},
                json=payload,
            ) as response:
                print(f"Response status: {response.status}")
                print(f"Response headers: {dict(response.headers)}")
                if response.status == 200:
                    result = await response.json()
                    print(f"Response content: {json.dumps(result, indent=2, ensure_ascii=False)}")
                else:
                    error_content = await response.text()
                    print(f"Error content: {error_content}")
        except Exception as e:
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(test_deepseek_api())
