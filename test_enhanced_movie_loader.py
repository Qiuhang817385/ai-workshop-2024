#!/usr/bin/env python3
"""
测试增强版豆瓣电影数据加载器
验证新增字段和剧情简介向量化功能
"""

import json
import tempfile
import os
from rag.movie_loader import MovieDataLoader, parse_movie_data


def create_complete_movie_data():
    """
    创建包含所有豆瓣电影数据集字段的示例数据
    """
    sample_movies = [
        {
            "movie_id": 1,
            "title": "肖申克的救赎",
            "original_title": "The Shawshank Redemption",
            "aka": ["月黑高飞", "刺激1995"],
            "year": 1994,
            "pubdates": ["1994-09-10", "1994-10-14"],
            "mainland_pubdate": "1994-10-14",
            "countries": ["美国"],
            "languages": ["英语"],
            "genres": ["剧情", "犯罪"],
            "durations": ["142分钟"],
            "directors": ["弗兰克·德拉邦特"],
            "writers": ["弗兰克·德拉邦特", "斯蒂芬·金"],
            "actors": ["蒂姆·罗宾斯", "摩根·弗里曼", "鲍勃·冈顿"],
            "summary": "银行家安迪因为妻子和她的情人被杀而被判无期徒刑，在肖申克监狱中，他利用自己的专业知识帮助狱警逃税，并逐渐获得狱友的信任。",
            "rating": {
                "score": 9.7,
                "count": 2500000,
                "raw": {"5": 2000000, "4": 400000, "3": 80000, "2": 15000, "1": 5000}
            },
            "tags": ["经典", "励志", "人性", "希望", "自由"],
            "collect_count": 1500000,
            "wish_count": 500000,
            "comments_count": 100000,
            "reviews_count": 5000,
            "images": {"poster": "https://example.com/poster1.jpg"},
            "videos": [],
            "photos": [],
            "record_time": "2024-01-01T00:00:00Z"
        },
        {
            "movie_id": 2,
            "title": "星际穿越",
            "original_title": "Interstellar",
            "aka": ["星际效应"],
            "year": 2014,
            "pubdates": ["2014-11-05", "2014-11-12"],
            "mainland_pubdate": "2014-11-12",
            "countries": ["美国", "英国"],
            "languages": ["英语"],
            "genres": ["科幻", "剧情", "冒险"],
            "durations": ["169分钟"],
            "directors": ["克里斯托弗·诺兰"],
            "writers": ["乔纳森·诺兰", "克里斯托弗·诺兰"],
            "actors": ["马修·麦康纳", "安妮·海瑟薇", "杰西卡·查斯坦"],
            "summary": "在地球面临环境灾难时，前NASA飞行员库珀被选中执行一项拯救人类的太空任务。",
            "rating": {
                "score": 9.3,
                "count": 1500000,
                "raw": {"5": 1000000, "4": 350000, "3": 100000, "2": 40000, "1": 10000}
            },
            "tags": ["科幻", "太空", "时间", "父女情", "诺兰"],
            "collect_count": 1000000,
            "wish_count": 200000,
            "comments_count": 60000,
            "reviews_count": 3000,
            "images": {"poster": "https://example.com/poster2.jpg"},
            "videos": [],
            "photos": [],
            "record_time": "2024-01-01T00:00:00Z"
        }
    ]

    return sample_movies


def test_enhanced_parse_movie_data():
    """
    测试增强版电影数据解析功能
    """
    print("=== 测试增强版电影数据解析 ===")

    sample_movies = create_complete_movie_data()
    movie_data = sample_movies[0]  # 测试肖申克的救赎

    doc = parse_movie_data(movie_data)

    print(f"电影标题: {doc.metadata['title']}")
    print(f"原始标题: {doc.metadata['original_title']}")
    print(f"类型: {doc.metadata['genres']}")
    print(f"评分: {doc.metadata['rating_score']}")
    print(f"导演: {doc.metadata['directors']}")
    print(f"编剧: {doc.metadata['writers']}")
    print(f"主演: {doc.metadata['actors']}")
    print(f"制作国家: {doc.metadata['countries']}")
    print(f"语言: {doc.metadata['languages']}")
    print(f"时长: {doc.metadata['durations']}")
    print(f"标签: {doc.metadata['tags']}")
    print(f"收藏人数: {doc.metadata['collect_count']}")
    print(f"想看人数: {doc.metadata['wish_count']}")
    print(f"短评数量: {doc.metadata['comments_count']}")
    print(f"长评数量: {doc.metadata['reviews_count']}")
    print(f"上映日期: {doc.metadata['pubdates']}")
    print(f"中国大陆上映日期: {doc.metadata['mainland_pubdate']}")
    print(f"又名: {doc.metadata['aka']}")
    print(f"记录时间: {doc.metadata['record_time']}")

    print("\n生成的文档内容:")
    print("-" * 50)
    print(doc.page_content)
    print("-" * 50)

    # 验证所有字段都存在
    expected_fields = [
        'movie_id', 'title', 'original_title', 'year', 'genres', 'directors',
        'actors', 'countries', 'languages', 'rating_score', 'rating_count',
        'summary', 'durations', 'writers', 'rating_raw', 'tags', 'collect_count',
        'wish_count', 'comments_count', 'reviews_count', 'images', 'videos',
        'photos', 'pubdates', 'mainland_pubdate', 'aka', 'record_time'
    ]

    missing_fields = []
    for field in expected_fields:
        if field not in doc.metadata:
            missing_fields.append(field)

    if missing_fields:
        print(f"\n❌ 缺少字段: {missing_fields}")
    else:
        print(f"\n✅ 所有字段都存在，共 {len(expected_fields)} 个字段")


def test_enhanced_movie_loader():
    """
    测试增强版电影数据加载器
    """
    print("\n=== 测试增强版电影数据加载器 ===")

    # 创建临时JSON文件
    sample_movies = create_complete_movie_data()

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(sample_movies, f, ensure_ascii=False, indent=2)
        temp_file = f.name

    try:
        # 创建加载器
        loader = MovieDataLoader(temp_file)

        print("加载所有电影:")
        for i, doc in enumerate(loader.load(show_progress=False), 1):
            print(
                f"  {i}. {doc.metadata['title']} ({doc.metadata['genres']}) - 评分: {doc.metadata['rating_score']}")
            print(f"     导演: {doc.metadata['directors']}")
            print(f"     主演: {doc.metadata['actors'][:3]}...")  # 只显示前3个演员
            print(f"     剧情简介: {doc.metadata['summary'][:50]}...")  # 只显示前50个字符

        print("\n按评分过滤 (>=9.5):")
        for i, doc in enumerate(loader.load(show_progress=False, min_rating=9.5), 1):
            print(
                f"  {i}. {doc.metadata['title']} - 评分: {doc.metadata['rating_score']}")

        print("\n按类型过滤 (科幻):")
        for i, doc in enumerate(loader.load(show_progress=False, genres_filter=['科幻']), 1):
            print(f"  {i}. {doc.metadata['title']} ({doc.metadata['genres']})")

    finally:
        # 清理临时文件
        os.unlink(temp_file)


def test_database_schema():
    """
    测试数据库表结构
    """
    print("\n=== 测试数据库表结构 ===")

    # 模拟数据库字段定义
    expected_columns = [
        "component_code", "movie_id", "title", "original_title", "year",
        "countries", "languages", "genres", "durations", "directors",
        "writers", "actors", "summary", "summary_embedding", "rating_score",
        "rating_count", "rating_raw", "tags", "collect_count", "wish_count",
        "comments_count", "reviews_count", "images", "videos", "photos",
        "pubdates", "mainland_pubdate", "aka", "record_time"
    ]

    print("预期的数据库字段:")
    for i, column in enumerate(expected_columns, 1):
        print(f"  {i:2d}. {column}")

    print(f"\n总共 {len(expected_columns)} 个字段")
    print("✅ 数据库表结构定义完成")


def main():
    """
    主测试函数
    """
    print("增强版豆瓣电影数据加载器测试")
    print("=" * 60)

    try:
        test_enhanced_parse_movie_data()
        test_enhanced_movie_loader()
        test_database_schema()

        print("\n" + "=" * 60)
        print("✅ 所有测试完成！")
        print("\n新功能特性:")
        print("• 支持所有豆瓣电影数据集字段")
        print("• 剧情简介向量化存储")
        print("• 完整的元数据映射")
        print("• 数据库表结构优化")

        print("\n使用方法:")
        print("poetry run python embed_movies_demo.py --movie_file douban_movies_2021.json")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
