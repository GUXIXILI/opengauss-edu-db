"""openGauss 数据库操作辅助脚本"""
import psycopg2
import sys
import json

def get_conn(dbname='mydb'):
    return psycopg2.connect(
        host='localhost', port=5432,
        database=dbname, user='gaussdb', password='MyPass@123'
    )

def run_query(sql, dbname='mydb'):
    conn = get_conn(dbname)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    conn.close()
    return rows

def run_dml(sql, dbname='mydb'):
    conn = get_conn(dbname)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute(sql)
    conn.close()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python db_helper.py <command> [args]")
        sys.exit(1)

    cmd = sys.argv[1]

    if cmd == 'query':
        sql = sys.argv[2]
        rows = run_query(sql)
        for row in rows:
            print(row)
    elif cmd == 'dml':
        sql = sys.argv[2]
        run_dml(sql)
        print("OK")
    elif cmd == 'check_mydb':
        rows = run_query("SELECT 'S813' as tbl, count(*) FROM S813 UNION ALL SELECT 'C813', count(*) FROM C813 UNION ALL SELECT 'SC813', count(*) FROM SC813 UNION ALL SELECT 'BK813', count(*) FROM BK813")
        for row in rows:
            print(f"{row[0]}: {row[1]}")
    elif cmd == 'create_peer_db':
        run_dml("CREATE DATABASE mydb_peer WITH TEMPLATE template0 ENCODING 'UTF8'", dbname='postgres')
        print("mydb_peer created")
    elif cmd == 'check_peer':
        rows = run_query('SELECT \'S398\' as tbl, count(*) FROM "S398" UNION ALL SELECT \'C398\', count(*) FROM "C398" UNION ALL SELECT \'SC398\', count(*) FROM "SC398" UNION ALL SELECT \'BK398\', count(*) FROM "BK398"', dbname='mydb_peer')
        for row in rows:
            print(f"{row[0]}: {row[1]}")
    elif cmd == 'peer_schema':
        # 查看同学表结构
        for table in ['S398', 'C398', 'SC398', 'BK398']:
            rows = run_query(f"SELECT column_name, data_type, character_maximum_length, numeric_precision, numeric_scale, is_nullable FROM information_schema.columns WHERE table_name = '{table.lower()}' ORDER BY ordinal_position", dbname='mydb_peer')
            print(f"\n=== {table} ===")
            for row in rows:
                print(f"  {row[0]}: {row[1]}(len={row[2]},prec={row[3]},scale={row[4]}), nullable={row[5]}")
    elif cmd == 'peer_analysis':
        dbname = 'mydb_peer'
        print("=== 成绩分布 ===")
        rows = run_query('SELECT min("GRADE"), max("GRADE"), avg("GRADE")::numeric(5,2), stddev("GRADE")::numeric(5,2) FROM "SC398" WHERE "GRADE" IS NOT NULL', dbname)
        print(f"  MIN={rows[0][0]}, MAX={rows[0][1]}, AVG={rows[0][2]}, STDDEV={rows[0][3]}")

        print("\n=== 成绩分段统计 ===")
        rows = run_query("""SELECT CASE WHEN "GRADE" IS NULL THEN 'NULL' WHEN "GRADE" < 60 THEN '<60' WHEN "GRADE" < 70 THEN '60-69' WHEN "GRADE" < 80 THEN '70-79' WHEN "GRADE" < 90 THEN '80-89' ELSE '90-100' END as grade_range, count(*), round(count(*)::numeric / (SELECT count(*) FROM "SC398") * 100, 2) as pct FROM "SC398" GROUP BY 1 ORDER BY 1""", dbname)
        for row in rows:
            print(f"  {row[0]}: {row[1]} ({row[2]}%)")

        print("\n=== NULL占比 ===")
        for table_col in [('"SC398"', '"GRADE"'), ('"S398"', '"HEIGHT"'), ('"S398"', '"BDATE"')]:
            rows = run_query(f'SELECT count(*) as total, count({table_col[1]}) as non_null, count(*) - count({table_col[1]}) as null_count, round((count(*) - count({table_col[1]}))::numeric / count(*) * 100, 2) as null_pct FROM {table_col[0]}', dbname)
            r = rows[0]
            print(f"  {table_col[0]}.{table_col[1]}: total={r[0]}, null={r[2]} ({r[3]}%)")

        print("\n=== 外键完整性 ===")
        rows = run_query('SELECT count(*) FROM "SC398" s WHERE NOT EXISTS (SELECT 1 FROM "S398" WHERE "S#" = s."S#")', dbname)
        print(f'  SC398中无对应S398的记录: {rows[0][0]}')
        rows = run_query('SELECT count(*) FROM "SC398" s WHERE NOT EXISTS (SELECT 1 FROM "C398" WHERE "C#" = s."C#")', dbname)
        print(f'  SC398中无对应C398的记录: {rows[0][0]}')

        print("\n=== 重复记录 ===")
        rows = run_query('SELECT "S#", count(*) FROM "S398" GROUP BY "S#" HAVING count(*) > 1 LIMIT 5', dbname)
        print(f"  S398重复学号: {len(rows)} 条")
        rows = run_query('SELECT "C#", count(*) FROM "C398" GROUP BY "C#" HAVING count(*) > 1 LIMIT 5', dbname)
        print(f"  C398重复课程号: {len(rows)} 条")
        rows = run_query('SELECT "S#", "C#", count(*) FROM "SC398" GROUP BY "S#", "C#" HAVING count(*) > 1 LIMIT 5', dbname)
        print(f"  SC398重复选课: {len(rows)} 条")

        print("\n=== 异常值检查 ===")
        rows = run_query('SELECT count(*) FROM "SC398" WHERE "GRADE" < 0 OR "GRADE" > 100', dbname)
        print(f"  成绩超范围(0-100): {rows[0][0]}")
        rows = run_query('SELECT count(*) FROM "S398" WHERE "HEIGHT" < 1.0 OR "HEIGHT" > 2.5', dbname)
        print(f"  身高异常(<1.0或>2.5): {rows[0][0]}")
        rows = run_query('SELECT count(*) FROM "C398" WHERE "CREDIT" < 0 OR "CREDIT" > 10', dbname)
        print(f"  学分异常(<0或>10): {rows[0][0]}")
        rows = run_query('SELECT count(*) FROM "C398" WHERE "PERIOD" < 0 OR "PERIOD" > 200', dbname)
        print(f"  学时异常(<0或>200): {rows[0][0]}")

        print("\n=== 性别分布 ===")
        rows = run_query('SELECT "SEX", count(*), round(count(*)::numeric / (SELECT count(*) FROM "S398") * 100, 2) FROM "S398" GROUP BY "SEX" ORDER BY 1', dbname)
        for row in rows:
            print(f"  {row[0]}: {row[1]} ({row[2]}%)")

        print("\n=== 触发器检查 ===")
        rows = run_query("SELECT tgname, tgtype, tgrelid::regclass FROM pg_trigger WHERE tgname NOT LIKE 'pg_%' AND tgname NOT LIKE 'RI_%'", dbname)
        for row in rows:
            print(f"  触发器: {row[0]}, 类型: {row[1]}, 表: {row[2]}")

        print("\n=== 视图检查 ===")
        rows = run_query("SELECT viewname FROM pg_views WHERE schemaname = 'public'", dbname)
        for row in rows:
            print(f"  视图: {row[0]}")

        print("\n=== BK398 检查 ===")
        rows = run_query('SELECT count(*), min("DDATE"), max("DDATE") FROM "BK398"', dbname)
        print(f"  BK398记录数: {rows[0][0]}, 时间范围: {rows[0][1]} ~ {rows[0][2]}")

    elif cmd == 'my_schema':
        # 查看自己的表结构用于对比
        for table in ['S813', 'C813', 'SC813', 'BK813']:
            rows = run_query(f"SELECT column_name, data_type, character_maximum_length, numeric_precision, numeric_scale, is_nullable FROM information_schema.columns WHERE table_name = '{table.lower()}' ORDER BY ordinal_position")
            print(f"\n=== {table} ===")
            for row in rows:
                print(f"  {row[0]}: {row[1]}(len={row[2]},prec={row[3]},scale={row[4]}), nullable={row[5]}")
