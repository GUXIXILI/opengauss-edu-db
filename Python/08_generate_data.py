import random
import numpy as np
from faker import Faker
import psycopg2
from psycopg2.extras import execute_values

fake = Faker('zh_CN')

conn = psycopg2.connect(
    host='localhost', port=5432,
    database='mydb', user='gaussdb', password='MyPass@123'
)
conn.autocommit = True

cur = conn.cursor()

existing_sno = set()
cur.execute('SELECT "S#" FROM S813')
for row in cur.fetchall():
    existing_sno.add(row[0])

students = []
for _ in range(1000 - 12):
    attempts = 0
    while attempts < 1000:
        sno = f"2021{random.randint(1000, 9999):04d}"
        if sno not in existing_sno:
            existing_sno.add(sno)
            break
        attempts += 1
    else:
        sno = f"2021{random.randint(10000, 99999):05d}"
        existing_sno.add(sno)
    name = fake.name()
    sex = random.choice(['男', '女'])
    bdate = f"{random.randint(2003, 2007)}-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
    height = random.randint(150, 195)
    dorm = f"东{random.choice([10,14,18])}-{random.randint(101, 699)}"
    students.append((sno, name, sex, bdate, height, dorm))

execute_values(cur,
    'INSERT INTO S813 ("S#", SNAME, SEX, BDATE, HEIGHT, DORM) VALUES %s',
    students, page_size=500)
print(f"Inserted {len(students)} students")

existing_cno = set()
cur.execute('SELECT "C#" FROM C813')
for row in cur.fetchall():
    existing_cno.add(row[0])

courses = []
course_prefixes = ['CS', 'EE', 'MA', 'PH', 'EN']
for i in range(100 - 8):
    attempts = 0
    while attempts < 1000:
        cno = f"{random.choice(course_prefixes)}-{random.randint(1, 99):02d}"
        if cno not in existing_cno:
            existing_cno.add(cno)
            break
        attempts += 1
    else:
        cno = f"{random.choice(course_prefixes)}-{random.randint(100, 999):03d}"
        existing_cno.add(cno)
    cname = f"课程_{i+1}"
    period = random.choice([32, 48, 64, 80])
    credit = random.choice([2, 3, 4, 5])
    teacher = fake.name()
    courses.append((cno, cname, period, credit, teacher))

execute_values(cur,
    'INSERT INTO C813 ("C#", CNAME, PERIOD, CREDIT, TEACHER) VALUES %s',
    courses, page_size=500)
print(f"Inserted {len(courses)} courses")

def generate_grade():
    grade = int(np.clip(np.random.normal(loc=72, scale=15), 0, 100))
    if np.random.random() < 0.03:
        return None
    return grade

cur.execute('SELECT "S#" FROM S813')
all_sno = [r[0] for r in cur.fetchall()]
cur.execute('SELECT "C#" FROM C813')
all_cno = [r[0] for r in cur.fetchall()]

existing_sc = set()
cur.execute('SELECT "S#", "C#" FROM SC813')
for row in cur.fetchall():
    existing_sc.add((row[0], row[1]))

sc_records = []
target = 20000 - 26
batch_count = 0
while len(sc_records) < target:
    sno = random.choice(all_sno)
    cno = random.choice(all_cno)
    if (sno, cno) not in existing_sc:
        existing_sc.add((sno, cno))
        grade = generate_grade()
        sc_records.append((sno, cno, grade))
        if len(sc_records) % 5000 == 0:
            print(f"Generated {len(sc_records)}/{target} SC records...")

execute_values(cur,
    'INSERT INTO SC813 ("S#", "C#", GRADE) VALUES %s',
    sc_records, page_size=500)
print(f"Inserted {len(sc_records)} SC records")

cur.execute("""
    DELETE FROM SC813
    WHERE ("S#", "C#") IN (
        SELECT "S#", "C#" FROM SC813
        WHERE GRADE < 60 OR GRADE IS NULL
        ORDER BY RANDOM() LIMIT 200
    )
""")
print(f"Deleted {cur.rowcount} low-grade SC records")

cur.execute("""
    SELECT 'S813' AS tbl, COUNT(*) AS cnt FROM S813
    UNION ALL SELECT 'C813', COUNT(*) FROM C813
    UNION ALL SELECT 'SC813', COUNT(*) FROM SC813
""")
for row in cur.fetchall():
    print(f"{row[0]}: {row[1]} rows")

cur.close()
conn.close()
print("Data generation complete!")
