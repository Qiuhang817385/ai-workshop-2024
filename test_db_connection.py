#!/usr/bin/env python3
"""
Windows 兼容的数据库连接测试脚本
测试 OceanBase 数据库连接
"""

import os
import sys
import dotenv

# 尝试导入 PyMySQL，如果失败则提示安装
try:
    import pymysql
    # 让 PyMySQL 模拟 MySQLdb
    pymysql.install_as_MySQLdb()
    import MySQLdb
except ImportError:
    print("❌ 未找到 PyMySQL 模块")
    print("请安装 PyMySQL: pip install PyMySQL")
    print("或者使用: poetry add PyMySQL")
    sys.exit(1)


def test_database_connection():
    """测试数据库连接"""

    # 加载环境变量
    dotenv.load_dotenv()

    # 获取数据库配置
    db_host = os.getenv("DB_HOST")
    db_port = int(os.getenv("DB_PORT", 3306))
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_name = os.getenv("DB_NAME")
    ssl_mode = os.getenv("DB_SSL_MODE")
    ssl_ca_path = os.getenv("DB_SSL_CA_PATH")

    print("=== OceanBase 数据库连接测试 ===")
    print(f"主机: {db_host}")
    print(f"端口: {db_port}")
    print(f"用户: {db_user}")
    print(f"数据库: {db_name}")
    print(f"SSL模式: {ssl_mode or '未配置'}")
    print(f"SSL证书: {ssl_ca_path or '未配置'}")
    print()

    # 检查必要的配置
    if not all([db_host, db_user, db_name]):
        print("❌ 缺少必要的数据库配置！")
        print("请确保 .env 文件中包含以下配置：")
        print("- DB_HOST")
        print("- DB_USER")
        print("- DB_NAME")
        return False

    try:
        # 构建连接参数
        connection_args = {
            "host": db_host,
            "port": db_port,
            "user": db_user,
            "db": db_name,
        }

        # 添加密码（如果存在）
        if db_password:
            connection_args["passwd"] = db_password

        # 添加 SSL 配置（如果存在）
        if ssl_mode and ssl_ca_path:
            connection_args["ssl_mode"] = ssl_mode
            connection_args["ssl"] = {"ca": ssl_ca_path}

        print("正在连接数据库...")
        connection = MySQLdb.connect(**connection_args)

        # 测试查询
        cursor = connection.cursor()
        cursor.execute("SELECT VERSION()")
        version = cursor.fetchone()

        print("✅ 数据库连接成功！")
        print(f"数据库版本: {version[0]}")

        # 检查当前数据库
        cursor.execute("SELECT DATABASE()")
        current_db = cursor.fetchone()
        print(f"当前数据库: {current_db[0]}")

        # 检查向量模块是否启用
        try:
            cursor.execute(
                "SHOW PARAMETERS LIKE '%ob_vector_memory_limit_percentage%'")
            vector_params = cursor.fetchall()

            if vector_params:
                print(f"向量模块参数: {vector_params[0]}")
            else:
                print("⚠️  未找到向量模块参数，可能需要启用向量功能")
        except Exception as e:
            print(f"⚠️  无法检查向量模块参数: {e}")

        # 测试基本查询
        try:
            cursor.execute("SHOW TABLES")
            tables = cursor.fetchall()
            print(f"数据库中的表数量: {len(tables)}")
            if tables:
                print("表列表:")
                for table in tables[:5]:  # 只显示前5个表
                    print(f"  - {table[0]}")
                if len(tables) > 5:
                    print(f"  ... 还有 {len(tables) - 5} 个表")
        except Exception as e:
            print(f"⚠️  无法查询表信息: {e}")

        cursor.close()
        connection.close()

        return True

    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        print("\n请检查以下配置：")
        print("1. 数据库主机地址是否正确")
        print("2. 端口号是否正确")
        print("3. 用户名和密码是否正确")
        print("4. SSL证书文件路径是否正确")
        print("5. 网络连接是否正常")
        print("6. 数据库服务是否正在运行")
        return False


def main():
    """主函数"""
    print("OceanBase AI Workshop - 数据库连接测试")
    print("=" * 50)

    # 检查 .env 文件是否存在
    if not os.path.exists('.env'):
        print("❌ .env 文件不存在！")
        print("请先创建 .env 文件并配置数据库连接信息")
        print("\n示例 .env 文件内容：")
        print("""
# OceanBase 数据库配置
DB_HOST="obmt72ebzq2ptts0-mi.aliyun-cn-hangzhou-internet.oceanbase.cloud"
DB_PORT="3306"
DB_USER="admin"
DB_PASSWORD="你的密码"
DB_NAME="database_example_03_python"

# SSL 配置
DB_SSL_MODE="VERIFY_CA"
DB_SSL_CA_PATH="你的ca.pem文件路径"
        """)
        sys.exit(1)

    # 测试连接
    success = test_database_connection()

    if success:
        print("\n🎉 数据库连接测试通过！")
        print("您可以继续使用项目了。")
        print("\n下一步操作：")
        print("1. 运行文档嵌入脚本准备数据")
        print("2. 启动聊天界面")
    else:
        print("\n💡 请检查配置后重试")
        sys.exit(1)


if __name__ == "__main__":
    main()
