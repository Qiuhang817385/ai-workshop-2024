#!/usr/bin/env python3
"""
测试 API 连接和配置
诊断嵌入 API 调用问题
"""

import os
import sys
import requests
import json
from dotenv import load_dotenv


def test_api_connection():
    """测试 API 连接"""

    # 加载环境变量
    load_dotenv()

    print("=== API 连接测试 ===")

    # 检查环境变量
    api_key = os.getenv("OPENAI_EMBEDDING_API_KEY")
    base_url = os.getenv("OPENAI_EMBEDDING_BASE_URL",
                         "https://dashscope.aliyuncs.com/compatible-mode/v1")
    model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-v3")

    print(f"API Key: {'已设置' if api_key else '❌ 未设置'}")
    print(f"Base URL: {base_url}")
    print(f"Model: {model}")
    print()

    if not api_key:
        print("❌ 请先设置 OPENAI_EMBEDDING_API_KEY 环境变量")
        return False

    # 测试 API 调用
    print("正在测试 API 调用...")

    try:
        url = f"{base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        data = {
            "input": ["测试文本"],
            "model": model,
            "encoding_format": "float",
            "dimensions": 1024
        }

        print(f"请求 URL: {url}")
        print(f"请求头: {headers}")
        print(f"请求数据: {json.dumps(data, indent=2, ensure_ascii=False)}")
        print()

        response = requests.post(url, headers=headers, json=data, timeout=30)

        print(f"响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"响应内容: {response.text[:500]}...")
        print()

        if response.status_code == 200:
            try:
                result = response.json()
                print("✅ API 调用成功！")
                print(
                    f"返回数据: {json.dumps(result, indent=2, ensure_ascii=False)}")
                return True
            except json.JSONDecodeError as e:
                print(f"❌ JSON 解析失败: {e}")
                print(f"原始响应: {response.text}")
                return False
        else:
            print(f"❌ API 调用失败，状态码: {response.status_code}")
            print(f"错误信息: {response.text}")
            return False

    except requests.exceptions.RequestException as e:
        print(f"❌ 网络请求失败: {e}")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False


def test_embedding_function():
    """测试嵌入函数"""

    print("\n=== 嵌入函数测试 ===")

    try:
        from rag.embeddings import get_embedding

        # 获取嵌入实例
        embedding = get_embedding(
            base_url=os.getenv("OPENAI_EMBEDDING_BASE_URL"),
            api_key=os.getenv("OPENAI_EMBEDDING_API_KEY"),
            model=os.getenv("OPENAI_EMBEDDING_MODEL")
        )

        print("✅ 嵌入函数创建成功")

        # 测试单个文本嵌入
        print("正在测试单个文本嵌入...")
        result = embedding.embed_query("测试文本")
        print(f"✅ 单个文本嵌入成功，向量维度: {len(result)}")

        # 测试多个文本嵌入
        print("正在测试多个文本嵌入...")
        results = embedding.embed_documents(["测试文本1", "测试文本2"])
        print(f"✅ 多个文本嵌入成功，数量: {len(results)}")

        return True

    except Exception as e:
        print(f"❌ 嵌入函数测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("OceanBase AI Workshop - API 连接诊断")
    print("=" * 50)

    # 检查 .env 文件
    if not os.path.exists('.env'):
        print("❌ .env 文件不存在！")
        print("请先创建 .env 文件并配置 API Key")
        return

    # 测试 API 连接
    api_success = test_api_connection()

    if api_success:
        # 测试嵌入函数
        embedding_success = test_embedding_function()

        if embedding_success:
            print("\n🎉 所有测试通过！")
            print("现在可以运行文档嵌入脚本了。")
        else:
            print("\n❌ 嵌入函数测试失败")
    else:
        print("\n❌ API 连接测试失败")
        print("请检查 API Key 和网络连接")


if __name__ == "__main__":
    main()
