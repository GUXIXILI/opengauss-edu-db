# openGauss 教务数据库系统（openGauss Edu DB）

基于 openGauss 5.0.0 的教务管理数据库系统，课程大作业，单人完成。涵盖建库建表、数据生成、CRUD、视图、触发器、索引优化、备份恢复与并发写入测试。

技术栈：openGauss 5.0.0 / SQL / Python / Java JDBC / Docker。

核心工作：设计教务领域数据模型，用 Python 生成 5000、1000、199999 三种规模模拟数据，用 Java 4 线程 JDBC 并发写入；实现 3 个视图和毫秒级触发器，为关键查询建 6 个 B-tree 索引并用 EXPLAIN 优化执行计划，用 gs_dump 完成备份恢复验证，课程评分 97/100。

项目性质：在 AI 辅助下完成，AI 主要参与脚本编写与调试，本人负责数据模型设计、SQL 方案、性能优化与结果验收。

# 数据库系统大作业成品

本压缩包包含实验过程中编写的代码与生成的数据集。

## 目录说明

- SQL：SQL 脚本代码
- Python：Python 脚本代码
- Java：Java 多线程插入代码及 JDBC 驱动
- backup：数据库备份文件（数据集）

## 复现步骤

1. 使用 Docker 启动 openGauss 数据库容器。
2. 进入容器或使用 psql 连接数据库。
3. 恢复备份：`psql -U <用户名> -d mydb -f backup/mydb_backup.sql`
4. 依次运行 SQL 目录下的脚本（01~07、12、14、15a~15d）。
5. 如需补充数据，可运行 Python 目录下的脚本。
6. 如需多线程插入测试，编译并运行 Java 目录下的 `JdbcMultiThreadInsert.java`。
