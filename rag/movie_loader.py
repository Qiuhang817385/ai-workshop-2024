import json
import os
import re
from typing import Iterator, List, Dict, Any
from pydantic import BaseModel
from langchain_core.documents import Document


class MovieMeta(BaseModel):
    """
    电影数据元数据
    """

    class Config:
        extra = "allow"

    movie_id: int
    title: str
    original_title: str
    year: int
    genres: List[str]
    directors: List[str]
    actors: List[str]
    countries: List[str]
    languages: List[str]
    rating_score: float
    rating_count: int
    summary: str
    component: str = "movies"  # 默认组件


# 电影类型到组件代码的映射
movie_component_mapping = {
    "剧情": 1,
    "喜剧": 2,
    "动作": 3,
    "爱情": 4,
    "科幻": 5,
    "恐怖": 6,
    "悬疑": 7,
    "惊悚": 8,
    "犯罪": 9,
    "战争": 10,
    "历史": 11,
    "传记": 12,
    "纪录片": 13,
    "音乐": 14,
    "歌舞": 15,
    "奇幻": 16,
    "冒险": 17,
    "家庭": 18,
    "儿童": 19,
    "动画": 20,
    "其他": 21,
}


def get_component_code(genres: List[str]) -> int:
    """
    根据电影类型获取组件代码
    如果电影有多个类型，返回第一个类型的代码
    """
    if not genres:
        return movie_component_mapping["其他"]

    # 按优先级排序，优先匹配更具体的类型
    priority_genres = ["纪录片", "动画", "音乐", "歌舞", "传记", "历史", "战争",
                       "科幻", "奇幻", "冒险", "动作", "爱情", "喜剧", "剧情",
                       "犯罪", "惊悚", "悬疑", "恐怖", "家庭", "儿童"]

    for genre in priority_genres:
        if genre in genres:
            return movie_component_mapping[genre]

    return movie_component_mapping["其他"]


def parse_movie_data(movie_data: Dict[str, Any]) -> Document:
    """
    解析单部电影数据，转换为Document格式
    """
    # 构建电影描述文本
    content_parts = []

    # 基本信息
    content_parts.append(f"电影标题：{movie_data.get('title', '')}")
    if movie_data.get('original_title') and movie_data['original_title'] != movie_data.get('title'):
        content_parts.append(f"原始标题：{movie_data['original_title']}")

    content_parts.append(f"上映年份：{movie_data.get('year', '')}")

    # 类型信息
    if movie_data.get('genres'):
        content_parts.append(f"类型：{', '.join(movie_data['genres'])}")

    # 制作信息
    if movie_data.get('countries'):
        content_parts.append(f"制作国家：{', '.join(movie_data['countries'])}")
    if movie_data.get('languages'):
        content_parts.append(f"语言：{', '.join(movie_data['languages'])}")

    # 创作人员
    if movie_data.get('directors'):
        content_parts.append(f"导演：{', '.join(movie_data['directors'])}")
    if movie_data.get('writers'):
        content_parts.append(f"编剧：{', '.join(movie_data['writers'])}")
    if movie_data.get('actors'):
        # 只取前5个主要演员
        actors = movie_data['actors'][:5]
        content_parts.append(f"主演：{', '.join(actors)}")

    # 评分信息
    rating = movie_data.get('rating', {})
    if rating.get('score'):
        content_parts.append(f"豆瓣评分：{rating['score']}/10")
    if rating.get('count'):
        content_parts.append(f"评分人数：{rating['count']}")

    # 其他统计信息
    if movie_data.get('collect_count'):
        content_parts.append(f"收藏人数：{movie_data['collect_count']}")
    if movie_data.get('wish_count'):
        content_parts.append(f"想看人数：{movie_data['wish_count']}")

    # 剧情简介
    if movie_data.get('summary'):
        content_parts.append(f"剧情简介：{movie_data['summary']}")

    # 标签信息
    if movie_data.get('tags'):
        tags = movie_data['tags'][:10]  # 只取前10个标签
        content_parts.append(f"标签：{', '.join(tags)}")

    content = "\n".join(content_parts)

    # 构建完整的元数据，包含所有豆瓣电影数据集字段
    genres = movie_data.get('genres', [])
    meta = MovieMeta(
        movie_id=movie_data.get('movie_id', 0),
        title=movie_data.get('title', ''),
        original_title=movie_data.get('original_title', ''),
        year=movie_data.get('year', 0),
        genres=genres,
        directors=movie_data.get('directors', []),
        actors=movie_data.get('actors', []),
        countries=movie_data.get('countries', []),
        languages=movie_data.get('languages', []),
        rating_score=rating.get('score', 0.0),
        rating_count=rating.get('count', 0),
        summary=movie_data.get('summary', ''),
    )

    # 添加所有其他字段到元数据中
    full_metadata = meta.model_dump()
    full_metadata.update({
        'durations': movie_data.get('durations', []),
        'writers': movie_data.get('writers', []),
        'rating_raw': movie_data.get('rating', {}),
        'tags': movie_data.get('tags', []),
        'collect_count': movie_data.get('collect_count', 0),
        'wish_count': movie_data.get('wish_count', 0),
        'comments_count': movie_data.get('comments_count', 0),
        'reviews_count': movie_data.get('reviews_count', 0),
        'images': movie_data.get('images', {}),
        'videos': movie_data.get('videos', []),
        'photos': movie_data.get('photos', []),
        'pubdates': movie_data.get('pubdates', []),
        'mainland_pubdate': movie_data.get('mainland_pubdate', ''),
        'aka': movie_data.get('aka', []),
        'record_time': movie_data.get('record_time', ''),
    })

    return Document(
        page_content=content,
        metadata=full_metadata
    )


class MovieDataLoader:
    """
    豆瓣电影数据加载器
    """

    def __init__(self, json_file_path: str):
        self.json_file_path = json_file_path

    def load(
        self,
        show_progress: bool = True,
        limit: int = 0,
        min_rating: float = 0.0,
        genres_filter: List[str] = None,
    ) -> Iterator[Document]:
        """
        加载豆瓣电影数据

        Args:
            show_progress: 是否显示进度条
            limit: 最大加载数量，0表示无限制
            min_rating: 最低评分过滤
            genres_filter: 类型过滤列表

        Returns:
            Document迭代器
        """
        if not os.path.exists(self.json_file_path):
            raise FileNotFoundError(f"电影数据文件不存在: {self.json_file_path}")

        print(f"正在加载电影数据: {self.json_file_path}")

        with open(self.json_file_path, 'r', encoding='utf-8') as f:
            movies_data = json.load(f)

        if not isinstance(movies_data, list):
            raise ValueError("电影数据格式错误，期望JSON数组格式")

        count = 0
        processed = 0

        for movie_data in movies_data:
            # 评分过滤
            rating = movie_data.get('rating', {})
            if rating.get('score', 0) < min_rating:
                continue

            # 类型过滤
            if genres_filter:
                movie_genres = movie_data.get('genres', [])
                if not any(genre in movie_genres for genre in genres_filter):
                    continue

            try:
                doc = parse_movie_data(movie_data)
                yield doc
                count += 1

                if show_progress and count % 100 == 0:
                    print(f"已处理 {count} 部电影...")

                if limit > 0 and count >= limit:
                    print(f"达到限制数量: {limit}, 停止处理")
                    break

            except Exception as e:
                print(
                    f"处理电影数据时出错 (ID: {movie_data.get('movie_id', 'unknown')}): {e}")
                continue

            processed += 1

        print(f"电影数据处理完成，共处理 {processed} 部电影，成功生成 {count} 个文档")


def get_movie_component_mapping():
    """
    获取电影组件映射
    """
    return movie_component_mapping
