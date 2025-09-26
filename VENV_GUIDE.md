# 虚拟环境使用指南

## 虚拟环境状态

✅ **虚拟环境已创建并配置完成！**

### 环境信息

- **Python 版本**: 3.10.6
- **虚拟环境路径**: `C:\Users\admin\AppData\Local\pypoetry\Cache\virtualenvs\ai-workshop-JU20JoU0-py3.10`
- **管理工具**: Poetry
- **状态**: 已激活并安装所有依赖

## 常用命令

### 1. 激活虚拟环境

```bash
# 使用 Poetry 运行命令（推荐）
poetry run python your_script.py

# 或者激活 shell
poetry shell
```

### 2. 安装新依赖

```bash
# 添加新依赖
poetry add package_name

# 添加开发依赖
poetry add --group dev package_name

# 安装所有依赖
poetry install
```

### 3. 运行项目

```bash
# 启动聊天界面
poetry run streamlit run --server.runOnSave false chat_ui.py

# 运行文档嵌入脚本
poetry run python embed_docs.py --doc_base doc_repos/oceanbase-doc/zh-CN/640.ob-vector-search

# 测试数据库连接
poetry run python test_connection.py

# 创建 .env 文件
poetry run python create_env.py
```

### 4. 查看环境信息

```bash
# 查看虚拟环境信息
poetry env info

# 查看已安装的包
poetry show

# 查看依赖树
poetry show --tree
```

## 已安装的主要依赖

- **streamlit**: 1.39.0 - Web 应用框架
- **langchain**: 0.3.7 - LLM 应用开发框架
- **langchain-openai**: 0.2.2 - OpenAI 集成
- **langchain-oceanbase**: 0.2.0 - OceanBase 集成
- **pyobvector**: 0.1.17 - OceanBase 向量存储 SDK
- **python-dotenv**: 1.0.1 - 环境变量管理
- **pymysql**: 1.1.1 - MySQL 数据库驱动

## 下一步操作

1. **配置环境变量**：

   ```bash
   poetry run python create_env.py
   ```

2. **测试数据库连接**：

   ```bash
   poetry run python test_connection.py
   ```

3. **启动项目**：
   ```bash
   poetry run streamlit run --server.runOnSave false chat_ui.py
   ```

## 注意事项

- 所有项目相关的命令都应该使用 `poetry run` 前缀
- 虚拟环境会自动管理依赖版本
- 如果需要退出虚拟环境，使用 `exit` 命令（如果使用了 `poetry shell`）
- 项目使用 Poetry 管理依赖，不需要手动使用 pip

## 故障排除

### 如果遇到依赖问题

```bash
# 重新安装所有依赖
poetry install --sync

# 清除缓存并重新安装
poetry cache clear --all pypi
poetry install
```

### 如果虚拟环境损坏

```bash
# 删除并重新创建虚拟环境
poetry env remove python
poetry install
```

虚拟环境已准备就绪，您可以开始使用项目了！🎉
