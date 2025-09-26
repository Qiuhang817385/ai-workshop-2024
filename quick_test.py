#!/usr/bin/env python3
"""
快速数据库连接测试
不需要 .env 文件，直接输入连接信息
"""

import sys

# 尝试导入 PyMySQL
try:
    import pymysql
    pymysql.install_as_MySQLdb()
    import MySQLdb
except ImportError:
    print("❌ 未找到 PyMySQL 模块")
    print("请先运行: poetry add PyMySQL")
    sys.exit(1)


def quick_test():
    """快速测试数据库连接"""

    print("=== OceanBase 数据库快速连接测试 ===")
    print("请输入数据库连接信息：")
    print()

    # 获取用户输入
    host = input(
        "主机地址 [obmt72ebzq2ptts0-mi.aliyun-cn-hangzhou-internet.oceanbase.cloud]: ").strip()
    if not host:
        host = "obmt72ebzq2ptts0-mi.aliyun-cn-hangzhou-internet.oceanbase.cloud"

    port = input("端口 [3306]: ").strip()
    if not port:
        port = 3306
    else:
        port = int(port)

    user = input("用户名 [admin]: ").strip()
    if not user:
        user = "admin"

    password = input("密码: ").strip()

    # database = input("数据库名 [database_example_03_python]: ").strip()
    # if not database:
    #     database = "database_example_03_python"
    database = input("数据库名 [database_example_03_python]: ").strip()
    if not database:
        database = "database_example_03_python"

    ssl_ca = input("SSL证书路径 (可选): ").strip()

    print("\n正在连接数据库...")

    try:
        # 构建连接参数
        connection_args = {
            "host": host,
            "port": port,
            "user": user,
            "db": database,
        }

        if password:
            connection_args["passwd"] = password

        if ssl_ca:
            connection_args["ssl_mode"] = "VERIFY_CA"
            connection_args["ssl"] = {"ca": ssl_ca}

        # 连接数据库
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

        # 检查表
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        print(f"数据库中的表数量: {len(tables)}")

        cursor.close()
        connection.close()

        print("\n🎉 连接测试成功！")
        print("现在您可以创建 .env 文件并配置项目了。")

        return True

    except Exception as e:
        print(f"❌ 数据库连接失败: {e}")
        print("\n请检查：")
        print("1. 网络连接是否正常")
        print("2. 主机地址和端口是否正确")
        print("3. 用户名和密码是否正确")
        print("4. SSL证书路径是否正确（如果使用SSL）")
        return False


if __name__ == "__main__":
    quick_test()
