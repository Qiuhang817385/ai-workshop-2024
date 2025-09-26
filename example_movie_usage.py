#!/usr/bin/env python3
"""
豆瓣电影数据处理使用示例
"""

import os
import json
from rag.movie_loader import MovieDataLoader, parse_movie_data


def create_sample_data():
    """
    创建示例电影数据
    """
    sample_movies = [
        {
            "movie_id": 1,
            "title": "肖申克的救赎",
            "original_title": "The Shawshank Redemption",
            "year": 1994,
            "genres": ["剧情", "犯罪"],
            "directors": ["弗兰克·德拉邦特"],
            "actors": ["蒂姆·罗宾斯", "摩根·弗里曼"],
            "countries": ["美国"],
            "languages": ["英语"],
            "rating": {"score": 9.7, "count": 2500000},
            "summary": "银行家安迪因为妻子和她的情人被杀而被判无期徒刑，在肖申克监狱中，他利用自己的专业知识帮助狱警逃税，并逐渐获得狱友的信任。",
            "tags": ["经典", "励志", "人性"],
            "collect_count": 1500000,
            "wish_count": 500000,
        },
        {
            "movie_id": 2,
            "title": "星际穿越",
            "original_title": "Interstellar",
            "year": 2014,
            "genres": ["科幻", "剧情", "冒险"],
            "directors": ["克里斯托弗·诺兰"],
            "actors": ["马修·麦康纳", "安妮·海瑟薇"],
            "countries": ["美国", "英国"],
            "languages": ["英语"],
            "rating": {"score": 9.3, "count": 1500000},
            "summary": "在地球面临环境灾难时，前NASA飞行员库珀被选中执行一项拯救人类的太空任务。",
            "tags": ["科幻", "太空", "时间", "父女情"],
            "collect_count": 1000000,
            "wish_count": 200000,
        }
    ]

    return sample_movies


def example_parse_single_movie():
    """
    示例：解析单部电影数据
    """
    print("=== 示例1：解析单部电影数据 ===")

    sample_movies = create_sample_data()
    movie_data = sample_movies[0]  # 肖申克的救赎

    # 解析电影数据
    doc = parse_movie_data(movie_data)

    print(f"电影标题: {doc.metadata['title']}")
    print(f"类型: {doc.metadata['genres']}")
    print(f"评分: {doc.metadata['rating_score']}")
    print(f"导演: {doc.metadata['directors']}")
    print(f"主演: {doc.metadata['actors']}")
    print("\n生成的文档内容:")
    print("-" * 50)
    print(doc.page_content)
    print("-" * 50)


def example_load_movies():
    """
    示例：批量加载电影数据
    """
    print("\n=== 示例2：批量加载电影数据 ===")

    # 创建临时JSON文件
    sample_movies = create_sample_data()

    import tempfile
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


def example_component_mapping():
    """
    示例：组件映射
    """
    print("\n=== 示例3：电影类型组件映射 ===")

    from rag.movie_loader import get_movie_component_mapping

    movie_cm = get_movie_component_mapping()

    test_genres = [
        ["剧情", "犯罪"],
        ["科幻", "剧情", "冒险"],
        ["动画", "家庭"],
        ["纪录片"],
        ["未知类型"],
    ]

    for genres in test_genres:
        # 模拟组件代码获取逻辑
        component_code = 21  # 默认其他类型
        if genres:
            priority_genres = ["纪录片", "动画", "音乐", "歌舞", "传记", "历史", "战争",
                               "科幻", "奇幻", "冒险", "动作", "爱情", "喜剧", "剧情",
                               "犯罪", "惊悚", "悬疑", "恐怖", "家庭", "儿童"]

            for genre in priority_genres:
                if genre in genres:
                    component_code = movie_cm[genre]
                    break

        # 找到对应的类型名称
        type_name = "其他"
        for name, code in movie_cm.items():
            if code == component_code:
                type_name = name
                break

        print(f"  {genres} -> {type_name} (代码: {component_code})")


def main():
    """
    主函数
    """
    print("豆瓣电影数据处理使用示例")
    print("=" * 60)

    try:
        example_parse_single_movie()
        example_load_movies()
        example_component_mapping()

        print("\n" + "=" * 60)
        print("示例演示完成！")
        print("\n要处理真实的豆瓣电影数据，请使用：")
        print("poetry run python embed_movies_demo.py --movie_file douban_movies_2021.json")

    except Exception as e:
        print(f"\n示例运行失败: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
