"""
API测试脚本
测试后端API接口
"""

import asyncio
import httpx
import json

BASE_URL = "http://localhost:8000"


async def test_health():
    """测试健康检查接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/health")
        print(f"Health check: {response.status_code} - {response.json()}")
        return response.status_code == 200


async def test_root():
    """测试根接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/")
        print(f"Root: {response.status_code} - {response.json()}")
        return response.status_code == 200


async def test_chat_text():
    """测试文字对话接口"""
    async with httpx.AsyncClient() as client:
        data = {
            "user_id": 1,
            "message": "灵山大佛有多高？",
            "session_id": "test_session_1",
            "content_type": "text"
        }
        response = await client.post(f"{BASE_URL}/api/chat/text", json=data)
        print(f"Chat text: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Reply: {result.get('reply', '')[:100]}...")
            print(f"  Emotion: {result.get('emotion', {})}")
        return response.status_code == 200


async def test_attractions():
    """测试景点列表接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/attractions")
        print(f"Attractions: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Total: {result.get('total', 0)}")
        return response.status_code == 200


async def test_routes():
    """测试路线推荐接口"""
    async with httpx.AsyncClient() as client:
        data = {
            "user_id": 1,
            "available_hours": 4.0,
            "interests": ["历史", "文化"],
            "group_size": 2
        }
        response = await client.post(f"{BASE_URL}/api/routes/recommend", json=data)
        print(f"Routes: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Route: {result.get('name', '')}")
            print(f"  Duration: {result.get('total_duration', 0)} hours")
        return response.status_code == 200


async def test_analytics():
    """测试数据分析接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/analytics/dashboard")
        print(f"Analytics: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Today visits: {result.get('overview', {}).get('today_visits', 0)}")
        return response.status_code == 200


async def test_knowledge_search():
    """测试知识库搜索接口"""
    async with httpx.AsyncClient() as client:
        data = {
            "query": "灵山大佛",
            "top_k": 5
        }
        response = await client.post(f"{BASE_URL}/api/knowledge/search", json=data)
        print(f"Knowledge search: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Results: {len(result.get('results', []))}")
        return response.status_code == 200


async def test_digital_human():
    """测试数字人配置接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/digital-human/configs")
        print(f"Digital human configs: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Configs: {len(result.get('configs', []))}")
        return response.status_code == 200


async def test_personalities():
    """测试性格列表接口"""
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{BASE_URL}/api/digital-human/personalities")
        print(f"Personalities: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"  Personalities: {len(result.get('personalities', []))}")
        return response.status_code == 200


async def run_all_tests():
    """运行所有测试"""
    print("=" * 50)
    print("灵山胜境AI数字人导游 - API测试")
    print("=" * 50)

    tests = [
        ("Health Check", test_health),
        ("Root", test_root),
        ("Chat Text", test_chat_text),
        ("Attractions", test_attractions),
        ("Routes", test_routes),
        ("Analytics", test_analytics),
        ("Knowledge Search", test_knowledge_search),
        ("Digital Human", test_digital_human),
        ("Personalities", test_personalities)
    ]

    results = []
    for name, test_func in tests:
        print(f"\n[Testing] {name}")
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"  Error: {e}")
            results.append((name, False))

    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {name}")

    print(f"\n总计: {passed}/{total} 通过")

    return passed == total


if __name__ == "__main__":
    asyncio.run(run_all_tests())
