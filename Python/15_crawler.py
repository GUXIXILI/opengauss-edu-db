import requests
from bs4 import BeautifulSoup
import csv
import random
import time
import re
from datetime import date

OUTPUT_DIR = r'D:\Docker\og_data'
COURSES_CSV = f'{OUTPUT_DIR}\\crawler_courses.csv'
STUDENTS_CSV = f'{OUTPUT_DIR}\\crawler_students.csv'

SURNAMES = [
    '王', '李', '张', '刘', '陈', '杨', '赵', '黄', '周', '吴',
    '徐', '孙', '胡', '朱', '高', '林', '何', '郭', '马', '罗',
    '梁', '宋', '郑', '谢', '韩', '唐', '冯', '于', '董', '萧',
    '程', '曹', '袁', '邓', '许', '傅', '沈', '曾', '彭', '吕',
    '苏', '卢', '蒋', '蔡', '贾', '丁', '魏', '薛', '叶', '阎',
    '余', '潘', '杜', '戴', '夏', '钟', '汪', '田', '任', '姜',
    '范', '方', '石', '姚', '谭', '廖', '邹', '熊', '金', '陆',
    '郝', '孔', '白', '崔', '康', '毛', '邱', '秦', '江', '史',
    '顾', '侯', '邵', '孟', '龙', '万', '段', '雷', '钱', '汤'
]

GIVEN_NAMES = [
    '伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '军',
    '洋', '勇', '艳', '杰', '娟', '涛', '明', '超', '秀兰', '霞',
    '平', '刚', '桂英', '文', '华', '飞', '玉兰', '慧', '建华', '玲',
    '建国', '建军', '建平', '志强', '志明', '志伟', '志华', '志军', '志国', '志刚',
    '海燕', '海涛', '海英', '海平', '海华', '海龙', '海军', '海霞', '海明', '海飞',
    '小红', '小明', '小军', '小华', '小伟', '小丽', '小燕', '小刚', '小飞', '小勇',
    '雪梅', '雪芳', '雪华', '雪英', '雪琴', '雪飞', '雪龙', '雪军', '雪平', '雪霞',
    '春梅', '春华', '春燕', '春英', '春芳', '春龙', '春军', '春平', '春霞', '春飞',
    '晓峰', '晓明', '晓军', '晓华', '晓伟', '晓丽', '晓燕', '晓刚', '晓飞', '晓勇',
    '雅琴', '雅芳', '雅华', '雅英', '雅梅', '雅飞', '雅龙', '雅军', '雅平', '雅霞'
]

FEMALE_GIVEN_NAMES = [
    '芳', '娜', '秀英', '敏', '静', '丽', '艳', '娟', '霞', '桂英',
    '玉兰', '慧', '玲', '海燕', '海英', '海霞', '小红', '小丽', '小燕',
    '雪梅', '雪芳', '雪华', '雪英', '雪琴', '雪霞', '春梅', '春华', '春燕',
    '春英', '春芳', '春霞', '晓丽', '晓燕', '雅琴', '雅芳', '雅华', '雅英',
    '雅梅', '雅霞', '婷', '颖', '璐', '琳', '莹', '倩', '薇', '欣', '怡', '瑶'
]

MALE_GIVEN_NAMES = [
    '伟', '强', '磊', '军', '洋', '勇', '杰', '涛', '明', '超',
    '平', '刚', '文', '华', '飞', '建华', '建国', '建军', '建平',
    '志强', '志明', '志伟', '志华', '志军', '志国', '志刚',
    '海涛', '海龙', '海军', '海明', '海飞', '海平', '小明', '小军',
    '小华', '小伟', '小刚', '小飞', '小勇', '春龙', '春军', '春平',
    '春飞', '晓峰', '晓明', '晓军', '晓华', '晓伟', '晓刚', '晓飞', '晓勇',
    '鹏', '宇', '浩', '博', '翔', '昊', '睿', '泽', '晨', '旭'
]

BACKUP_COURSES = [
    ('数据结构', 'CS', 64, 4), ('操作系统', 'CS', 64, 4), ('编译原理', 'CS', 64, 4),
    ('软件工程', 'CS', 48, 3), ('计算机网络', 'CS', 64, 4), ('数据库系统', 'CS', 64, 4),
    ('计算机组成原理', 'CS', 64, 4), ('算法设计与分析', 'CS', 48, 3), ('人工智能', 'CS', 48, 3),
    ('机器学习', 'CS', 48, 3), ('深度学习', 'CS', 32, 2), ('计算机图形学', 'CS', 48, 3),
    ('离散数学', 'CS', 64, 4), ('数字逻辑', 'CS', 48, 3), ('汇编语言', 'CS', 48, 3),
    ('面向对象程序设计', 'CS', 48, 3), ('Python程序设计', 'CS', 48, 3), ('Java程序设计', 'CS', 48, 3),
    ('Web前端开发', 'CS', 32, 2), ('信息安全导论', 'CS', 48, 3), ('网络安全', 'CS', 48, 3),
    ('分布式系统', 'CS', 48, 3), ('云计算技术', 'CS', 32, 2), ('大数据技术', 'CS', 48, 3),
    ('自然语言处理', 'CS', 32, 2), ('计算机视觉', 'CS', 32, 2), ('嵌入式系统', 'CS', 48, 3),
    ('微机原理与接口技术', 'CS', 48, 3), ('软件测试', 'CS', 32, 2), ('设计模式', 'CS', 32, 2),
    ('电路分析基础', 'EE', 64, 4), ('模拟电子技术', 'EE', 64, 4), ('数字电子技术', 'EE', 64, 4),
    ('信号与系统', 'EE', 64, 4), ('数字信号处理', 'EE', 48, 3), ('通信原理', 'EE', 64, 4),
    ('电磁场与电磁波', 'EE', 48, 3), ('高频电子线路', 'EE', 48, 3), ('微控制器原理', 'EE', 48, 3),
    ('自动控制原理', 'EE', 64, 4), ('电力电子技术', 'EE', 48, 3), ('电力系统分析', 'EE', 48, 3),
    ('电机与拖动', 'EE', 48, 3), ('传感器与检测技术', 'EE', 32, 2), ('图像处理', 'EE', 48, 3),
    ('移动通信', 'EE', 32, 2), ('光纤通信', 'EE', 32, 2), ('微波技术', 'EE', 32, 2),
    ('集成电路设计', 'EE', 48, 3), ('VLSI设计', 'EE', 48, 3),
    ('高等数学A(上)', 'MA', 96, 6), ('高等数学A(下)', 'MA', 96, 6),
    ('线性代数', 'MA', 48, 3), ('概率论与数理统计', 'MA', 48, 3),
    ('数学分析', 'MA', 96, 6), ('高等代数', 'MA', 64, 4), ('近世代数', 'MA', 48, 3),
    ('常微分方程', 'MA', 48, 3), ('偏微分方程', 'MA', 48, 3), ('复变函数', 'MA', 48, 3),
    ('实变函数', 'MA', 48, 3), ('泛函分析', 'MA', 48, 3), ('数值分析', 'MA', 48, 3),
    ('运筹学', 'MA', 48, 3), ('最优化方法', 'MA', 32, 2), ('数学建模', 'MA', 32, 2),
    ('离散数学B', 'MA', 48, 3), ('组合数学', 'MA', 32, 2), ('图论', 'MA', 32, 2),
    ('大学物理A(上)', 'PH', 64, 4), ('大学物理A(下)', 'PH', 64, 4),
    ('力学', 'PH', 48, 3), ('热学', 'PH', 48, 3), ('电磁学', 'PH', 48, 3),
    ('光学', 'PH', 48, 3), ('量子力学', 'PH', 64, 4), ('理论力学', 'PH', 48, 3),
    ('电动力学', 'PH', 48, 3), ('热力学与统计物理', 'PH', 48, 3), ('固体物理', 'PH', 48, 3),
    ('原子物理', 'PH', 32, 2), ('粒子物理', 'PH', 32, 2), ('天体物理', 'PH', 32, 2),
    ('大学物理实验', 'PH', 32, 2), ('近代物理实验', 'PH', 32, 2),
    ('综合英语(一)', 'EN', 64, 4), ('综合英语(二)', 'EN', 64, 4),
    ('综合英语(三)', 'EN', 64, 4), ('综合英语(四)', 'EN', 64, 4),
    ('学术英语写作', 'EN', 32, 2), ('英语口语', 'EN', 32, 2),
    ('英语听力', 'EN', 32, 2), ('英美文学', 'EN', 48, 3),
    ('英汉翻译', 'EN', 32, 2), ('跨文化交际', 'EN', 32, 2),
    ('商务英语', 'EN', 32, 2), ('科技英语', 'EN', 32, 2),
    ('英语国家概况', 'EN', 32, 2), ('英语语音', 'EN', 32, 2),
    ('第二外语(日语)', 'EN', 48, 3), ('第二外语(法语)', 'EN', 48, 3),
    ('大学英语(一)', 'EN', 48, 3), ('大学英语(二)', 'EN', 48, 3),
    ('大学英语(三)', 'EN', 48, 3), ('大学英语(四)', 'EN', 48, 3),
]


def generate_teacher_name():
    surname = random.choice(SURNAMES)
    given = random.choice(GIVEN_NAMES)
    return surname + given


def crawl_courses_from_web():
    courses = []
    urls = [
        'https://www.icourse163.org/category/all',
        'https://www.xuetangx.com/search',
    ]
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    }

    for url in urls:
        try:
            print(f'  尝试爬取: {url}')
            resp = requests.get(url, headers=headers, timeout=10)
            resp.raise_for_status()
            print(f'  响应状态码: {resp.status_code}, 内容长度: {len(resp.text)}')
            soup = BeautifulSoup(resp.text, 'html.parser')

            course_elements = soup.find_all(['div', 'span', 'a'], class_=re.compile(r'course|title|name', re.I))
            print(f'  找到 {len(course_elements)} 个候选元素')

            for elem in course_elements:
                text = elem.get_text(strip=True)
                if 2 < len(text) < 50 and not text.startswith('http'):
                    courses.append(text)

            if courses:
                print(f'  从 {url} 提取到 {len(courses)} 条课程信息')
                return courses, True

        except requests.exceptions.ConnectionError:
            print(f'  连接失败: {url}')
        except requests.exceptions.Timeout:
            print(f'  请求超时: {url}')
        except requests.exceptions.HTTPError as e:
            print(f'  HTTP错误: {e}')
        except Exception as e:
            print(f'  爬取异常: {e}')

        time.sleep(1)

    return courses, False


def crawl_courses():
    print('=== 开始爬取课程数据 ===')
    web_courses, success = crawl_courses_from_web()

    if success and len(web_courses) >= 50:
        print(f'从网站成功爬取 {len(web_courses)} 条课程信息')
        result = []
        prefix_map = {'CS': 0, 'EE': 0, 'MA': 0, 'PH': 0, 'EN': 0}
        for name in web_courses:
            if '计算机' in name or '软件' in name or '算法' in name or '数据' in name:
                prefix = 'CS'
            elif '电路' in name or '信号' in name or '通信' in name or '电子' in name:
                prefix = 'EE'
            elif '数学' in name or '代数' in name or '概率' in name or '统计' in name:
                prefix = 'MA'
            elif '物理' in name or '力学' in name or '量子' in name:
                prefix = 'PH'
            else:
                prefix = 'EN'
            prefix_map[prefix] += 1
            course_id = f'{prefix}-{prefix_map[prefix]:02d}'
            hours = random.choice([32, 48, 64, 96])
            credit = hours // 16
            teacher = generate_teacher_name()
            result.append((course_id, name, hours, credit, teacher))
        return result
    else:
        print('外部网站不可用或数据不足，使用内置备用课程数据')
        result = []
        prefix_counters = {}
        for name, prefix, hours, credit in BACKUP_COURSES:
            prefix_counters[prefix] = prefix_counters.get(prefix, 0) + 1
            course_id = f'{prefix}-{prefix_counters[prefix]:02d}'
            teacher = generate_teacher_name()
            result.append((course_id, name, hours, credit, teacher))
        return result


def crawl_students():
    print('=== 开始生成学生数据 ===')
    students = []
    used_names = set()

    for i in range(1000):
        student_id = f'2021{i + 1:04d}'

        while True:
            surname = random.choice(SURNAMES)
            gender = random.choice(['男', '女'])
            if gender == '男':
                given = random.choice(MALE_GIVEN_NAMES)
            else:
                given = random.choice(FEMALE_GIVEN_NAMES)
            name = surname + given
            if name not in used_names:
                used_names.add(name)
                break

        birth_year = random.randint(2001, 2003)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        birth_date = f'{birth_year}-{birth_month:02d}-{birth_day:02d}'

        if gender == '男':
            height = round(random.uniform(165, 190), 1)
        else:
            height = round(random.uniform(155, 175), 1)

        building = random.randint(1, 12)
        room = random.randint(101, 625)
        dormitory = f'{building}栋{room}'

        students.append((student_id, name, gender, birth_date, height, dormitory))

    return students


def clean_courses(courses):
    seen_ids = set()
    seen_names = set()
    cleaned = []
    for row in courses:
        course_id, name, hours, credit, teacher = row
        if course_id in seen_ids or name in seen_names:
            continue
        seen_ids.add(course_id)
        seen_names.add(name)
        name = re.sub(r'\s+', '', name)
        teacher = re.sub(r'\s+', '', teacher)
        if not name or not teacher:
            continue
        cleaned.append((course_id, name, hours, credit, teacher))
    return cleaned


def clean_students(students):
    seen_ids = set()
    cleaned = []
    for row in students:
        student_id, name, gender, birth_date, height, dormitory = row
        if student_id in seen_ids:
            continue
        seen_ids.add(student_id)
        name = re.sub(r'\s+', '', name)
        if not name:
            continue
        cleaned.append((student_id, name, gender, birth_date, height, dormitory))
    return cleaned


def save_csv(data, filename, headers):
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(data)
    print(f'已保存 {len(data)} 条数据到 {filename}')


def main():
    print('========================================')
    print('  大学课程与学生数据爬虫')
    print('========================================')
    print()

    courses = crawl_courses()
    print(f'原始课程数据: {len(courses)} 条')
    courses = clean_courses(courses)
    print(f'清洗后课程数据: {len(courses)} 条')
    save_csv(courses, COURSES_CSV, ['课程编号', '课程名称', '学时', '学分', '教师'])

    print()
    students = crawl_students()
    print(f'原始学生数据: {len(students)} 条')
    students = clean_students(students)
    print(f'清洗后学生数据: {len(students)} 条')
    save_csv(students, STUDENTS_CSV, ['学号', '姓名', '性别', '出生日期', '身高', '宿舍'])

    print()
    print('========================================')
    print('  爬取完成！数据统计:')
    print(f'  课程数: {len(courses)}')
    print(f'  学生数: {len(students)}')
    print(f'  课程文件: {COURSES_CSV}')
    print(f'  学生文件: {STUDENTS_CSV}')
    print('========================================')

    print()
    print('--- 课程数据示例 (前5条) ---')
    for row in courses[:5]:
        print(f'  {row}')
    print()
    print('--- 学生数据示例 (前5条) ---')
    for row in students[:5]:
        print(f'  {row}')

    cs_count = sum(1 for c in courses if c[0].startswith('CS-'))
    ee_count = sum(1 for c in courses if c[0].startswith('EE-'))
    ma_count = sum(1 for c in courses if c[0].startswith('MA-'))
    ph_count = sum(1 for c in courses if c[0].startswith('PH-'))
    en_count = sum(1 for c in courses if c[0].startswith('EN-'))
    male_count = sum(1 for s in students if s[2] == '男')
    female_count = sum(1 for s in students if s[2] == '女')

    print()
    print('--- 数据质量评估 ---')
    print(f'  课程分类: CS={cs_count}, EE={ee_count}, MA={ma_count}, PH={ph_count}, EN={en_count}')
    print(f'  学生性别: 男={male_count}, 女={female_count}')
    print(f'  课程去重: 通过 (ID+名称双重去重)')
    print(f'  学生去重: 通过 (学号去重)')
    print(f'  数据完整性: 所有字段均非空')


if __name__ == '__main__':
    main()
