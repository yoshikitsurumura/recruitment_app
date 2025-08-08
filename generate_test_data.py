import csv
import os
import random
from datetime import datetime, timedelta

# Define paths and headers (should match data_manager.py)
DATA_FILE = os.path.join("C:\\Users\\mayum\\recruitment_app", 'recruitment_data.csv')
HEADERS = [
    "候補者ID", "氏名", "応募日", "応募チャネル", "募集職種", "希望勤務地域", "現在のステータス",
    "書類選考_合否", "書類選考_実施日", "書類選考_評価者", "書類選考_コメント",
    "一次面接_合否", "一次面接_実施日", "一次面接_評価者", "一次面接_コメント",
    "二次面接_合否", "二次面接_実施日", "二次面接_評価者", "二次面接_コメント",
    "最終面接_合否", "最終面接_実施日", "最終面接_評価者", "最終面接_コメント",
    "内定ステータス", "内定回答期限", "入社予定日"
]

# Dropdown options (should match data_manager.py)
DROPDOWN_OPTIONS = {
    "応募チャネル": ["採用サイト", "エージェント", "リファラル", "求人媒体A", "求人媒体B", "その他"],
    "募集職種": ["エンジニア", "デザイナー", "営業", "マーケター", "人事", "その他"],
    "希望勤務地域": ["東京", "大阪", "福岡", "リモート", "その他"],
    "現在のステータス": [
        "応募", "書類選考中", "一次面接設定済", "一次面接実施済", 
        "二次面接設定済", "二次面接実施済", "最終面接設定済", "最終面接実施済",
        "内定済", "入社承諾済", "不合格", "辞退"
    ],
    "合否": ["", "合格", "不合格", "辞退"],
    "内定ステータス": ["", "内定通知済", "内定承諾", "内定辞退"]
}

# 日本の一般的な姓と名
JAPANESE_SURNAMES = [
    "佐藤", "鈴木", "高橋", "田中", "渡辺", "伊藤", "山本", "中村", "小林", "加藤",
    "吉田", "山田", "佐々木", "山口", "松本", "井上", "木村", "林", "斎藤", "清水"
]
JAPANESE_GIVEN_NAMES = [
    "太郎", "次郎", "花子", "一郎", "健太", "悠", "陽菜", "結衣", "拓海", "大輔",
    "美咲", "彩", "翔太", "優", "葵", "陸", "さくら", "ひなた", "蓮", "湊"
]

# 日本の主要な採用媒体
JAPANESE_RECRUITMENT_MEDIA = [
    "リクナビNEXT", "マイナビ転職", "doda", "Indeed", "Green", "Wantedly",
    "ビズリーチ", "リクルートエージェント", "マイナビエージェント", "パソナキャリア", "その他"
]

EVALUATORS = ["評価者A", "評価者B", "評価者C"]

def random_date(start, end):
    """Generate a random date between start and end datetime objects."""
    return start + timedelta(
        seconds=random.randint(0, int((end - start).total_seconds()))
    )

def generate_random_candidate(candidate_id_counter):
    candidate = {header: "" for header in HEADERS}
    candidate["候補者ID"] = str(candidate_id_counter)
    
    # Generate random Japanese name
    surname = random.choice(JAPANESE_SURNAMES)
    given_name = random.choice(JAPANESE_GIVEN_NAMES)
    candidate["氏名"] = f"{surname}{given_name}"

    # Random 応募日 within the last year
    today = datetime.now()
    one_year_ago = today - timedelta(days=365)
    apply_date = random_date(one_year_ago, today)
    candidate["応募日"] = apply_date.strftime("%Y-%m-%d")

    # Use Japanese recruitment media
    candidate["応募チャネル"] = random.choice(JAPANESE_RECRUITMENT_MEDIA)
    candidate["募集職種"] = random.choice(DROPDOWN_OPTIONS["募集職種"])
    candidate["希望勤務地域"] = random.choice(DROPDOWN_OPTIONS["希望勤務地域"])
    candidate["現在のステータス"] = "応募"

    current_stage_date = apply_date

    # Simulate progression
    stages = [
        ("書類選考", "書類選考_合否", "書類選考_実施日", "書類選考_評価者", "書類選考_コメント", "書類選考中"),
        ("一次面接", "一次面接_合否", "一次面接_実施日", "一次面接_評価者", "一次面接_コメント", "一次面接設定済"),
        ("二次面接", "二次面接_合否", "二次面接_実施日", "二次面接_評価者", "二次面接_コメント", "二次面接設定済"),
        ("最終面接", "最終面接_合否", "最終面接_実施日", "最終面接_評価者", "最終面接_コメント", "最終面接設定済"),
    ]

    passed_previous_stage = True
    for stage_name, status_field, date_field, evaluator_field, comment_field, status_in_progress in stages:
        if not passed_previous_stage:
            break # If failed previous stage, stop progression

        # Randomly decide if candidate proceeds to this stage (e.g., 80% chance to proceed)
        if random.random() < 0.8:
            candidate["現在のステータス"] = status_in_progress # Update status to "in progress" for this stage

            # Randomly decide pass/fail for this stage (e.g., 70% pass rate)
            if random.random() < 0.7:
                candidate[status_field] = "合格"
                # Date for this stage (after previous stage, within a few days/weeks)
                stage_date = random_date(current_stage_date + timedelta(days=random.randint(1, 7)), current_stage_date + timedelta(days=random.randint(7, 20)))
                candidate[date_field] = stage_date.strftime("%Y-%m-%d")
                candidate[evaluator_field] = random.choice(EVALUATORS)
                candidate[comment_field] = f"{stage_name}合格コメント"
                current_stage_date = stage_date # Update current_stage_date for next stage
                
                # Update current status if passed
                if stage_name == "書類選考":
                    candidate["現在のステータス"] = "一次面接設定済"
                elif stage_name == "一次面接":
                    candidate["現在のステータス"] = "二次面接設定済"
                elif stage_name == "二次面接":
                    candidate["現在のステータス"] = "最終面接設定済"
                elif stage_name == "最終面接":
                    candidate["現在のステータス"] = "内定済"

            else:
                candidate[status_field] = "不合格"
                stage_date = random_date(current_stage_date + timedelta(days=random.randint(1, 7)), current_stage_date + timedelta(days=random.randint(7, 20)))
                candidate[date_field] = stage_date.strftime("%Y-%m-%d")
                candidate[evaluator_field] = random.choice(EVALUATORS)
                candidate[comment_field] = f"{stage_name}不合格コメント"
                candidate["現在のステータス"] = "不合格" # Final status if failed
                passed_previous_stage = False # Stop progression
        else:
            # Candidate did not proceed to this stage (e.g., dropped out)
            candidate["現在のステータス"] = "辞退"
            passed_previous_stage = False
            break

    # Handle final offer stage if all previous stages passed
    if passed_previous_stage and candidate["現在のステータス"] == "内定済":
        if random.random() < 0.6: # 60% chance to accept offer
            candidate["内定ステータス"] = "内定承諾"
            candidate["内定回答期限"] = (current_stage_date + timedelta(days=random.randint(7, 14))).strftime("%Y-%m-%d")
            candidate["入社予定日"] = (current_stage_date + timedelta(days=random.randint(30, 90))).strftime("%Y-%m-%d")
            candidate["現在のステータス"] = "入社承諾済"
        else:
            candidate["内定ステータス"] = "内定辞退"
            candidate["内定回答期限"] = (current_stage_date + timedelta(days=random.randint(7, 14))).strftime("%Y-%m-%d")
            candidate["現在のステータス"] = "辞退" # Final status if declined offer

    return candidate

# Load existing data (should only be header)
try:
    with open(DATA_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        existing_data = list(reader)
        if not existing_data and reader.fieldnames != HEADERS: # If file is empty or header is wrong
            existing_data = [] # Start fresh
except FileNotFoundError:
    existing_data = [] # File doesn't exist, start fresh

# Determine starting ID for new candidates
if existing_data:
    max_id = 0
    for row in existing_data:
        try:
            if row.get("候補者ID") and row["候補者ID"].isdigit():
                max_id = max(max_id, int(row["候補者ID"]))
        except ValueError:
            continue
    candidate_id_counter = max_id + 1
else:
    candidate_id_counter = 1

# Generate 100 new candidates
new_candidates = []
for _ in range(100):
    new_candidates.append(generate_random_candidate(candidate_id_counter))
    candidate_id_counter += 1

# Append new candidates to existing data
all_data = existing_data + new_candidates

# Save all data back to CSV
with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=HEADERS)
    writer.writeheader()
    writer.writerows(all_data)

print(f"Successfully generated and saved 100 random candidates to {DATA_FILE}")