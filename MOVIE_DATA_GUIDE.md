# 豆瓣电影数据集处理指南

本指南介绍如何使用本项目处理豆瓣电影数据集，将其转换为向量数据并存储到 OceanBase 数据库中。

## 功能特性

- 支持豆瓣电影 JSON 数据格式
- 智能电影类型分类和分区存储
- 支持评分和类型过滤
- 自动生成可搜索的电影描述文档
- 与现有 RAG 系统完全兼容
- **新增**：完整支持豆瓣电影数据集所有字段
- **新增**：剧情简介向量化存储，支持语义搜索
- **新增**：数据库表结构优化，包含 29 个字段

## 文件说明

### 核心文件

- `rag/movie_loader.py` - 豆瓣电影数据加载器
- `embed_movies_demo.py` - 电影数据嵌入脚本
- `test_movie_loader.py` - 功能测试脚本

### 数据格式

支持的豆瓣电影数据字段（完整版）：

| 字段              | 中文描述         | 数据类型     | 说明           |
| ----------------- | ---------------- | ------------ | -------------- |
| movie_id          | 电影唯一标识     | int          | 必填           |
| title             | 中文标题         | string       | 必填           |
| original_title    | 原始标题         | string       | 可选           |
| aka               | 又名列表         | list[string] | 可选           |
| year              | 上映年份         | int          | 必填           |
| pubdates          | 所有上映日期     | list[string] | 可选           |
| mainland_pubdate  | 中国大陆上映日期 | string       | 可选           |
| countries         | 制作国家         | list[string] | 可选           |
| languages         | 语言             | list[string] | 可选           |
| genres            | 类型列表         | list[string] | 用于分区       |
| durations         | 时长             | list[string] | 可选           |
| directors         | 导演列表         | list[string] | 可选           |
| writers           | 编剧列表         | list[string] | 可选           |
| actors            | 演员列表         | list[string] | 可选           |
| summary           | 剧情简介         | string       | 重要内容       |
| summary_embedding | 剧情简介向量     | string(JSON) | **新增**向量化 |
| rating.score      | 豆瓣评分         | float        | 用于过滤       |
| rating.count      | 评分人数         | int          | 可选           |
| rating.raw        | 原始评分结构     | dict         | 可选           |
| tags              | 标签列表         | list[string] | 可选           |
| collect_count     | 收藏人数         | int          | 可选           |
| wish_count        | 想看人数         | int          | 可选           |
| comments_count    | 短评数量         | int          | 可选           |
| reviews_count     | 长评数量         | int          | 可选           |
| images            | 海报数据         | dict         | 可选           |
| videos            | 视频数据         | list[dict]   | 可选           |
| photos            | 剧照数据         | list[dict]   | 可选           |
| record_time       | 记录时间         | string       | 可选           |

## 使用方法

### 1. 准备数据

将豆瓣电影数据文件 `douban_movies_2021.json` 放在项目根目录下。

### 2. 基本使用

```bash
# 处理所有电影数据（默认限制1000部，最低评分6.0）
poetry run python embed_movies_demo.py --movie_file douban_movies_2021.json

# 处理更多电影，提高最低评分要求
poetry run python embed_movies_demo.py \
    --movie_file douban_movies_2021.json \
    --limit 5000 \
    --min_rating 7.0

# 只处理特定类型的电影
poetry run python embed_movies_demo.py \
    --movie_file douban_movies_2021.json \
    --genres 科幻 动作 剧情

# 指定自定义表名
poetry run python embed_movies_demo.py \
    --movie_file douban_movies_2021.json \
    --table_name my_movies
```

### 3. 参数说明

| 参数         | 类型   | 默认值       | 说明                   |
| ------------ | ------ | ------------ | ---------------------- |
| --movie_file | string | 必填         | 豆瓣电影 JSON 文件路径 |
| --table_name | string | movie_corpus | 存储表名               |
| --batch_size | int    | 10           | 批量插入数量           |
| --limit      | int    | 1000         | 最大处理数量           |
| --min_rating | float  | 6.0          | 最低评分过滤           |
| --genres     | list   | None         | 类型过滤列表           |
| --echo       | flag   | False        | 显示 SQL 语句          |

### 4. 电影类型分区

系统会根据电影的主要类型自动分配到不同的分区：

| 类型   | 组件代码 | 说明     |
| ------ | -------- | -------- |
| 剧情   | 1        | 剧情片   |
| 喜剧   | 2        | 喜剧片   |
| 动作   | 3        | 动作片   |
| 爱情   | 4        | 爱情片   |
| 科幻   | 5        | 科幻片   |
| 恐怖   | 6        | 恐怖片   |
| 悬疑   | 7        | 悬疑片   |
| 惊悚   | 8        | 惊悚片   |
| 犯罪   | 9        | 犯罪片   |
| 战争   | 10       | 战争片   |
| 历史   | 11       | 历史片   |
| 传记   | 12       | 传记片   |
| 纪录片 | 13       | 纪录片   |
| 音乐   | 14       | 音乐片   |
| 歌舞   | 15       | 歌舞片   |
| 奇幻   | 16       | 奇幻片   |
| 冒险   | 17       | 冒险片   |
| 家庭   | 18       | 家庭片   |
| 儿童   | 19       | 儿童片   |
| 动画   | 20       | 动画片   |
| 其他   | 21       | 其他类型 |

### 5. 剧情简介向量化

系统会自动对每部电影的剧情简介进行向量化处理：

- **向量化字段**：`summary_embedding`
- **存储格式**：JSON 字符串格式的向量数组
- **用途**：支持基于剧情内容的语义搜索
- **示例**：剧情简介"银行家安迪因为妻子和她的情人被杀而被判无期徒刑..."会被转换为 1024 维的向量数组

### 6. 生成的文档格式

每部电影会被转换为一个包含以下信息的文档：

```
电影标题：肖申克的救赎
原始标题：The Shawshank Redemption
上映年份：1994
类型：剧情, 犯罪
制作国家：美国
语言：英语
导演：弗兰克·德拉邦特
编剧：弗兰克·德拉邦特, 斯蒂芬·金
主演：蒂姆·罗宾斯, 摩根·弗里曼, 鲍勃·冈顿
豆瓣评分：9.7/10
评分人数：2500000
收藏人数：1500000
想看人数：500000
剧情简介：银行家安迪因为妻子和她的情人被杀而被判无期徒刑...
标签：经典, 励志, 人性, 希望, 自由
```

## 测试功能

运行测试脚本验证功能：

```bash
poetry run python test_movie_loader.py
```

测试包括：

- 单部电影数据解析
- 批量数据加载
- 评分和类型过滤
- 组件映射逻辑

## 与现有系统集成

处理完电影数据后，可以像使用其他文档一样进行查询：

```bash
# 启动聊天界面，指定电影数据表
TABLE_NAME=movie_corpus poetry run streamlit run --server.runOnSave false chat_ui.py
```

**注意**：电影数据将存储在 `database_example_04_node` 数据库中，而不是默认的数据库。

## 示例查询

在聊天界面中可以尝试以下查询：

### 基础查询

- "推荐一些高评分的科幻电影"
- "有哪些经典的剧情片？"
- "找一些 1990 年代的美国电影"
- "推荐一些由诺兰导演的电影"
- "有哪些评分超过 9 分的电影？"

### 语义搜索（基于剧情简介向量化）

- "找一些关于监狱和救赎的电影"
- "推荐关于太空探索和时间的电影"
- "有哪些讲述友谊和希望的影片？"
- "找一些关于家庭和成长的动画片"
- "推荐关于爱情和分离的电影"

## 注意事项

1. 确保 OceanBase 数据库已正确配置并启用了向量模块
2. 处理大量数据时建议分批进行，避免内存溢出
3. 可以根据需要调整 `batch_size` 参数来优化性能
4. 建议先处理少量数据测试，确认无误后再处理完整数据集

## 故障排除

### 常见问题

1. **内存不足**：减少 `batch_size` 或 `limit` 参数
2. **数据库连接失败**：检查 `.env` 文件中的数据库配置
3. **向量模块未启用**：脚本会自动尝试启用，如失败请手动设置
4. **JSON 格式错误**：确保数据文件格式正确
5. **表结构错误**：如果遇到字段长度错误，脚本会自动重新创建表结构

### 调试模式

使用 `--echo` 参数查看详细的 SQL 执行过程：

```bash
poetry run python embed_movies_demo.py --movie_file douban_movies_2021.json --echo
```
