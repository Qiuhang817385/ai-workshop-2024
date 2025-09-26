#!/usr/bin/env python3
"""
豆瓣电影数据嵌入使用示例
"""

import os
import json
import tempfile
from rag.movie_loader import MovieDataLoader


def create_sample_movie_data():
    """
    创建示例电影数据用于演示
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
        },
        {
            "movie_id": 3,
            "title": "千与千寻",
            "original_title": "千と千尋の神隠し",
            "year": 2001,
            "genres": ["动画", "奇幻", "冒险"],
            "directors": ["宫崎骏"],
            "actors": ["柊瑠美", "入野自由"],
            "countries": ["日本"],
            "languages": ["日语"],
            "rating": {"score": 9.4, "count": 1800000},
            "summary": "10岁的荻野千寻是一个看起来非常普通的四年级小学生，她随父母搬家来到一个陌生的城镇准备开始一个全新的生活。",
            "tags": ["动画", "奇幻", "宫崎骏", "吉卜力"],
            "collect_count": 1200000,
            "wish_count": 300000,
        }
    ]

    return sample_movies


def main():
    """
    主函数 - 演示如何使用电影数据嵌入脚本
    """
    print("豆瓣电影数据嵌入使用示例")
    print("=" * 50)

    # 创建示例数据文件
    sample_movies = create_sample_movie_data()

    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(sample_movies, f, ensure_ascii=False, indent=2)
        temp_file = f.name

    try:
        print(f"已创建示例数据文件: {temp_file}")
        print("\n示例电影数据:")
        for i, movie in enumerate(sample_movies, 1):
            print(
                f"  {i}. {movie['title']} ({movie['genres']}) - 评分: {movie['rating']['score']}")

        print("\n" + "=" * 50)
        print("使用说明:")
        print("1. 将您的豆瓣电影数据文件命名为 douban_movies_2021.json")
        print("2. 将文件放在项目根目录下")
        print("3. 运行以下命令处理数据:")
        print()
        print("   # 基本使用（处理1000部电影，最低评分6.0）")
        print(
            "   poetry run python embed_movies_demo.py --movie_file douban_movies_2021.json")
        print()
        print("   # 处理更多电影，提高评分要求")
        print("   poetry run python embed_movies_demo.py \\")
        print("       --movie_file douban_movies_2021.json \\")
        print("       --limit 5000 \\")
        print("       --min_rating 7.0")
        print()
        print("   # 只处理特定类型的电影")
        print("   poetry run python embed_movies_demo.py \\")
        print("       --movie_file douban_movies_2021.json \\")
        print("       --genres 科幻 动作 剧情")
        print()
        print("   # 指定自定义表名")
        print("   poetry run python embed_movies_demo.py \\")
        print("       --movie_file douban_movies_2021.json \\")
        print("       --table_name my_movies")
        print()
        print("   # 调试模式（显示SQL语句）")
        print("   poetry run python embed_movies_demo.py \\")
        print("       --movie_file douban_movies_2021.json \\")
        print("       --echo")

        print("\n" + "=" * 50)
        print("重要提示:")
        print("• 数据将存储到数据库: database_example_04_node")
        print("• 默认表名: movie_corpus")
        print("• 确保 OceanBase 数据库已正确配置")
        print("• 建议先处理少量数据测试")

        print("\n" + "=" * 50)
        print("处理完成后，可以启动聊天界面查询电影数据:")
        print("TABLE_NAME=movie_corpus poetry run streamlit run --server.runOnSave false chat_ui.py")

    finally:
        # 清理临时文件
        os.unlink(temp_file)


if __name__ == "__main__":
    main()
