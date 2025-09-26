from connection import connection_args
from sqlalchemy import Column, Integer, String, Float, Text, JSON
from pyobvector import ObListPartition, RangeListPartInfo
from rag.movie_loader import MovieDataLoader, get_movie_component_mapping
from rag.embeddings import get_embedding
from langchain_core.documents import Document
from langchain_oceanbase.vectorstores import OceanbaseVectorStore
import os
import uuid
import argparse
import dotenv

dotenv.load_dotenv()


parser = argparse.ArgumentParser(description="豆瓣电影数据嵌入脚本")
parser.add_argument(
    "--movie_file",
    type=str,
    required=True,
    help="豆瓣电影数据JSON文件路径",
)
parser.add_argument(
    "--table_name",
    type=str,
    help="存储电影数据的表名",
    default="movie_corpus",
)
parser.add_argument(
    "--batch_size",
    type=int,
    help="批量插入的电影数量",
    default=10,
)
parser.add_argument(
    "--limit",
    type=int,
    default=1000,
    help="最大处理的电影数量",
)
parser.add_argument(
    "--min_rating",
    type=float,
    default=6.0,
    help="最低评分过滤",
)
parser.add_argument(
    "--genres",
    type=str,
    nargs="+",
    help="类型过滤列表",
    default=None,
)
parser.add_argument(
    "--echo",
    action="store_true",
    help="显示SQL查询语句",
)

args = parser.parse_args()
print("参数配置:", args)

# 初始化嵌入模型
embeddings = get_embedding(
    ollama_url=os.getenv("OLLAMA_URL") or None,
    ollama_token=os.getenv("OLLAMA_TOKEN") or None,
    base_url=os.getenv("OPENAI_EMBEDDING_BASE_URL") or None,
    api_key=os.getenv("OPENAI_EMBEDDING_API_KEY") or None,
    model=os.getenv("OPENAI_EMBEDDING_MODEL") or None,
)

# 获取电影组件映射
movie_cm = get_movie_component_mapping()

# 修改连接参数，指定数据库名称
movie_connection_args = connection_args.copy()
movie_connection_args["db_name"] = "database_example_04_node"

# 初始化OceanBase向量存储
vs = OceanbaseVectorStore(
    embedding_function=embeddings,
    table_name=args.table_name,
    connection_args=movie_connection_args,
    metadata_field="metadata",
    extra_columns=[
        # 主键和分区字段
        Column("component_code", Integer, primary_key=True),

        # 豆瓣电影数据集字段
        Column("movie_id", Integer, nullable=False),  # 电影唯一标识
        Column("title", String(500), nullable=False),  # 中文标题
        Column("original_title", String(500)),  # 原始标题
        Column("year", Integer),  # 上映年份
        Column("countries", JSON),  # 制作国家列表
        Column("languages", JSON),  # 语言列表
        Column("genres", JSON),  # 类型列表
        Column("durations", JSON),  # 时长列表
        Column("directors", JSON),  # 导演列表
        Column("writers", JSON),  # 编剧列表
        Column("actors", JSON),  # 演员列表
        Column("summary", Text),  # 剧情简介
        Column("summary_embedding", Text),  # 剧情简介向量（存储为JSON字符串）
        Column("rating_score", Float),  # 豆瓣评分
        Column("rating_count", Integer),  # 评分人数
        Column("rating_raw", JSON),  # 原始评分结构
        Column("tags", JSON),  # 标签列表
        Column("collect_count", Integer),  # 收藏人数
        Column("wish_count", Integer),  # 想看人数
        Column("comments_count", Integer),  # 短评数量
        Column("reviews_count", Integer),  # 长评数量
        Column("images", JSON),  # 海报数据
        Column("videos", JSON),  # 视频数据
        Column("photos", JSON),  # 剧照数据
        Column("pubdates", JSON),  # 所有上映日期
        Column("mainland_pubdate", String(20)),  # 中国大陆上映日期
        Column("aka", JSON),  # 又名列表
        Column("record_time", String(50)),  # 记录时间
    ],
    partitions=ObListPartition(
        is_list_columns=False,
        list_part_infos=[RangeListPartInfo(k, v) for k, v in movie_cm.items()]
        + [RangeListPartInfo("p22", "DEFAULT")],  # 默认分区
        list_expr="component_code",
    ),
    echo=args.echo,
)

# 检查并启用向量模块
print("检查向量模块配置...")
vals = []
params = vs.obvector.perform_raw_text_sql(
    "SHOW PARAMETERS LIKE '%ob_vector_memory_limit_percentage%'"
)
for row in params:
    val = int(row[6])
    vals.append(val)

if len(vals) == 0:
    print("未找到 ob_vector_memory_limit_percentage 参数")
    exit(1)

if any(val == 0 for val in vals):
    try:
        vs.obvector.perform_raw_text_sql(
            "ALTER SYSTEM SET ob_vector_memory_limit_percentage = 30"
        )
        print("已启用向量模块")
    except Exception as e:
        print("启用向量模块失败")
        print("错误信息:", e)
        exit(1)

# 设置查询超时
vs.obvector.perform_raw_text_sql("SET ob_query_timeout=100000000")


def insert_movie_batch(docs: list[Document]):
    """
    批量插入电影数据
    """
    if not docs:
        return

    # 为每个文档确定组件代码并准备额外字段
    extras = []
    for doc in docs:
        metadata = doc.metadata
        genres = metadata.get('genres', [])
        component_code = 21  # 默认其他类型

        if genres:
            # 按优先级匹配第一个类型
            priority_genres = ["纪录片", "动画", "音乐", "歌舞", "传记", "历史", "战争",
                               "犯罪", "惊悚", "悬疑", "恐怖", "科幻", "奇幻", "冒险",
                               "动作", "爱情", "喜剧", "剧情", "家庭", "儿童"]

            for genre in priority_genres:
                if genre in genres:
                    component_code = movie_cm[genre]
                    break

        # 对剧情简介进行向量化
        summary = metadata.get('summary', '')
        summary_embedding = None
        if summary:
            try:
                summary_embedding_vector = embeddings.embed_query(summary)
                # 将向量转换为JSON字符串存储
                import json
                summary_embedding = json.dumps(summary_embedding_vector)
            except Exception as e:
                print(
                    f"剧情简介向量化失败 (电影ID: {metadata.get('movie_id', 'unknown')}): {e}")
                summary_embedding = None

        # 准备所有字段数据
        extra_data = {
            "component_code": component_code,
            "movie_id": metadata.get('movie_id', 0),
            "title": metadata.get('title', ''),
            "original_title": metadata.get('original_title', ''),
            "year": metadata.get('year', 0),
            "countries": metadata.get('countries', []),
            "languages": metadata.get('languages', []),
            "genres": metadata.get('genres', []),
            "durations": metadata.get('durations', []),
            "directors": metadata.get('directors', []),
            "writers": metadata.get('writers', []),
            "actors": metadata.get('actors', []),
            "summary": summary,
            "summary_embedding": summary_embedding,
            "rating_score": metadata.get('rating_score', 0.0),
            "rating_count": metadata.get('rating_count', 0),
            "rating_raw": metadata.get('rating_raw', {}),
            "tags": metadata.get('tags', []),
            "collect_count": metadata.get('collect_count', 0),
            "wish_count": metadata.get('wish_count', 0),
            "comments_count": metadata.get('comments_count', 0),
            "reviews_count": metadata.get('reviews_count', 0),
            "images": metadata.get('images', {}),
            "videos": metadata.get('videos', []),
            "photos": metadata.get('photos', []),
            "pubdates": metadata.get('pubdates', []),
            "mainland_pubdate": metadata.get('mainland_pubdate', ''),
            "aka": metadata.get('aka', []),
            "record_time": metadata.get('record_time', ''),
        }

        extras.append(extra_data)

    # 确定分区名称（使用第一个文档的类型）
    first_genres = docs[0].metadata.get('genres', [])
    partition_name = "其他"
    if first_genres:
        priority_genres = ["纪录片", "动画", "音乐", "歌舞", "传记", "历史", "战争",
                           "犯罪", "惊悚", "悬疑", "恐怖", "科幻", "奇幻", "冒险",
                           "动作", "爱情", "喜剧", "剧情", "家庭", "儿童"]

        for genre in priority_genres:
            if genre in first_genres:
                partition_name = genre
                break

    try:
        vs.add_documents(
            docs,
            ids=[str(uuid.uuid4()) for _ in range(len(docs))],
            extras=extras,
            partition_name=partition_name,
        )
        print(f"成功插入 {len(docs)} 部电影到分区 '{partition_name}'")
    except Exception as e:
        print(f"插入电影数据失败: {e}")


def main():
    """
    主函数
    """
    print("开始处理豆瓣电影数据...")
    print(f"数据将存储到数据库: database_example_04_node")
    print(f"表名: {args.table_name}")

    # 初始化电影数据加载器
    loader = MovieDataLoader(args.movie_file)

    # 加载电影数据
    batch = []
    total_processed = 0

    try:
        for doc in loader.load(
            show_progress=True,
            limit=args.limit,
            min_rating=args.min_rating,
            genres_filter=args.genres,
        ):
            batch.append(doc)

            if len(batch) == args.batch_size:
                insert_movie_batch(batch)
                total_processed += len(batch)
                batch = []

        # 处理剩余的文档
        if len(batch) > 0:
            insert_movie_batch(batch)
            total_processed += len(batch)

        print(f"\n电影数据处理完成！")
        print(f"总共处理了 {total_processed} 部电影")
        print(f"数据已存储到表: {args.table_name}")

    except Exception as e:
        print(f"处理电影数据时出错: {e}")
        raise


if __name__ == "__main__":
    main()
