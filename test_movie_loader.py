#!/usr/bin/env python3
"""
测试豆瓣电影数据加载器
"""

import json
import tempfile
import os
from rag.movie_loader import MovieDataLoader, parse_movie_data, get_movie_component_mapping


def create_sample_movie_data():
    """
    创建示例电影数据用于测试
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
            "title": "阿甘正传",
            "original_title": "Forrest Gump",
            "aka": [],
            "year": 1994,
            "pubdates": ["1994-06-23", "1994-07-06"],
            "mainland_pubdate": "1994-07-06",
            "countries": ["美国"],
            "languages": ["英语"],
            "genres": ["剧情", "爱情"],
            "durations": ["142分钟"],
            "directors": ["罗伯特·泽米吉斯"],
            "writers": ["埃里克·罗斯", "温斯顿·格鲁姆"],
            "actors": ["汤姆·汉克斯", "罗宾·怀特", "加里·西尼斯"],
            "summary": "阿甘是一个智商只有75的男孩，但他凭借自己的善良和坚持，在人生中创造了奇迹。",
            "rating": {
                "score": 9.5,
                "count": 2000000,
                "raw": {"5": 1500000, "4": 350000, "3": 100000, "2": 40000, "1": 10000}
            },
            "tags": ["励志", "爱情", "人生", "坚持", "奇迹"],
            "collect_count": 1200000,
            "wish_count": 300000,
            "comments_count": 80000,
            "reviews_count": 4000,
            "images": {"poster": "https://example.com/poster2.jpg"},
            "videos": [],
            "photos": [],
            "record_time": "2024-01-01T00:00:00Z"
        },
        {
            "movie_id": 3,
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
            "images": {"poster": "https://example.com/poster3.jpg"},
            "videos": [],
            "photos": [],
            "record_time": "2024-01-01T00:00:00Z"
        }
    ]

    return sample_movies


def test_parse_movie_data():
    """
    测试单部电影数据解析
    """
    print("=== 测试单部电影数据解析 ===")

    sample_movies = create_sample_movie_data()
    movie_data = sample_movies[0]  # 测试肖申克的救赎

    doc = parse_movie_data(movie_data)

    print(f"电影标题: {doc.metadata['title']}")
    print(f"类型: {doc.metadata['genres']}")
    print(f"评分: {doc.metadata['rating_score']}")
    print(f"组件代码: {get_movie_component_mapping()['剧情']}")
    print("\n文档内容预览:")
    print(doc.page_content[:200] + "...")
    print("\n元数据:")
    for key, value in doc.metadata.items():
        print(f"  {key}: {value}")


def test_movie_loader():
    """
    测试电影数据加载器
    """
    print("\n=== 测试电影数据加载器 ===")

    # 创建临时JSON文件
    sample_movies = create_sample_movie_data()

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(sample_movies, f, ensure_ascii=False, indent=2)
        temp_file = f.name

    try:
        # 测试加载器
        loader = MovieDataLoader(temp_file)

        print("测试基本加载:")
        count = 0
        for doc in loader.load(show_progress=False, limit=2):
            print(
                f"  电影 {count + 1}: {doc.metadata['title']} ({doc.metadata['genres']})")
            count += 1

        print(f"\n测试评分过滤 (min_rating=9.5):")
        count = 0
        for doc in loader.load(show_progress=False, min_rating=9.5):
            print(
                f"  电影 {count + 1}: {doc.metadata['title']} (评分: {doc.metadata['rating_score']})")
            count += 1

        print(f"\n测试类型过滤 (genres=['科幻']):")
        count = 0
        for doc in loader.load(show_progress=False, genres_filter=['科幻']):
            print(
                f"  电影 {count + 1}: {doc.metadata['title']} ({doc.metadata['genres']})")
            count += 1

    finally:
        # 清理临时文件
        os.unlink(temp_file)


def test_component_mapping():
    """
    测试组件映射
    """
    print("\n=== 测试组件映射 ===")

    movie_cm = get_movie_component_mapping()

    test_cases = [
        (["剧情", "犯罪"], "剧情"),
        (["科幻", "剧情", "冒险"], "科幻"),
        (["动画", "家庭"], "动画"),
        (["纪录片"], "纪录片"),
        (["未知类型"], "其他"),
        ([], "其他"),
    ]

    for genres, expected in test_cases:
        # 模拟get_component_code函数的逻辑
        component_code = 21  # 默认其他类型
        if genres:
            priority_genres = ["纪录片", "动画", "音乐", "歌舞", "传记", "历史", "战争",
                               "科幻", "奇幻", "冒险", "动作", "爱情", "喜剧", "剧情",
                               "犯罪", "惊悚", "悬疑", "恐怖", "家庭", "儿童"]

            for genre in priority_genres:
                if genre in genres:
                    component_code = movie_cm[genre]
                    break

        expected_code = movie_cm[expected]
        status = "✓" if component_code == expected_code else "✗"
        print(f"  {status} {genres} -> {expected} (代码: {component_code})")


def main():
    """
    主测试函数
    """
    print("豆瓣电影数据加载器测试")
    print("=" * 50)

    try:
        test_parse_movie_data()
        test_movie_loader()
        test_component_mapping()

        print("\n" + "=" * 50)
        print("所有测试完成！")

    except Exception as e:
        print(f"\n测试失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
