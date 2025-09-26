# Windows 系统配置指南

## 问题说明

您遇到的问题是：

1. Windows 系统没有 `mysql` 命令
2. 需要测试 OceanBase 数据库连接

## 解决方案

我已经为您创建了 Windows 兼容的测试工具：

### 1. Python 测试脚本

- `test_db_connection.py` - 使用 Python 测试数据库连接
- `test_connection.bat` - Windows 批处理文件，双击即可运行

### 2. 使用步骤

#### 步骤 1: 创建 .env 文件

在项目根目录创建 `.env` 文件，内容如下：

```bash
# OceanBase 数据库配置
DB_HOST="obmt72ebzq2ptts0-mi.aliyun-cn-hangzhou-internet.oceanbase.cloud"
DB_PORT="3306"
DB_USER="admin"
DB_PASSWORD="你的实际密码"
DB_NAME="database_example_03_python"

# SSL 配置
DB_SSL_MODE="VERIFY_CA"
DB_SSL_CA_PATH="你的ca.pem文件完整路径"

# 其他必要配置
API_KEY="你的通义千问API_KEY"
OPENAI_EMBEDDING_API_KEY="你的嵌入API_KEY"
LLM_MODEL="qwen-turbo-2024-11-01"
LLM_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
OPENAI_EMBEDDING_BASE_URL="https://dashscope.aliyuncs.com/compatible-mode/v1"
OPENAI_EMBEDDING_MODEL="text-embedding-v3"
UI_LANG="zh"
ECHO=false
TABLE_NAME="documents"
```

#### 步骤 2: 测试数据库连接

**方法一：使用批处理文件（推荐）**

```cmd
# 双击运行
test_connection.bat
```

**方法二：使用命令行**

```cmd
# 使用 Poetry 运行
poetry run python test_db_connection.py

# 或者直接使用 Python（如果已安装依赖）
python test_db_connection.py
```

### 3. 测试脚本功能

测试脚本会检查：

- ✅ 数据库连接是否成功
- ✅ 数据库版本信息
- ✅ 当前数据库名称
- ✅ 向量模块是否启用
- ✅ 数据库中的表信息

### 4. 常见问题解决

#### 问题 1: 缺少 MySQLdb 模块

```cmd
# 安装 MySQLdb
poetry add MySQLdb

# 或者
pip install MySQLdb
```

#### 问题 2: SSL 证书路径问题

- 确保 `ca.pem` 文件存在
- 使用完整的绝对路径，如：`C:\path\to\ca.pem`
- 确保文件路径中没有中文字符

#### 问题 3: 网络连接问题

- 检查防火墙设置
- 确保可以访问 OceanBase 云服务
- 检查网络代理设置

### 5. 成功标志

如果看到以下输出，说明连接成功：

```
✅ 数据库连接成功！
数据库版本: 4.3.3.1
当前数据库: database_example_03_python
🎉 数据库连接测试通过！
```

### 6. 下一步操作

连接成功后，您可以：

1. 运行文档嵌入脚本准备数据
2. 启动聊天界面进行测试

```cmd
# 启动聊天界面
poetry run streamlit run --server.runOnSave false chat_ui.py
```

## 注意事项

1. 确保 `.env` 文件在项目根目录
2. 密码和 API Key 不要包含特殊字符
3. SSL 证书路径使用正斜杠或双反斜杠
4. 所有配置值都要用双引号包围
