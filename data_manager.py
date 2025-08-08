import csv
import os
from collections import defaultdict
from datetime import datetime, timedelta

DATA_FILE = os.path.join(os.path.dirname(__file__), 'recruitment_data.csv')
HEADERS = [
    "候補者ID", "氏名", "応募日", "応募チャネル", "募集職種", "希望勤務地域", "現在のステータス",
    "書類選考_合否", "書類選考_実施日", "書類選考_評価者", "書類選考_コメント",
    "一次面接_合否", "一次面接_実施日", "一次面接_評価者", "一次面接_コメント",
    "二次面接_合否", "二次面接_実施日", "二次面接_評価者", "二次面接_コメント",
    "最終面接_合否", "最終面接_実施日", "最終面接_評価者", "最終面接_コメント",
    "内定ステータス", "内定回答期限", "入社予定日", "備考"
]

# ドロップダウンリストの選択肢を定義
DROPDOWN_OPTIONS = {
    "応募チャネル": ["採用サイト", "エージェント", "リファラル", "求人媒体A", "求人媒体B", "その他"],
    "募集職種": ["エンジニア", "デザイナー", "営業", "マーケター", "人事", "その他"],
    "希望勤務地域": ["東京", "大阪", "福岡", "リモート", "その他"],
    "現在のステータス": [
        "応募", "書類選考中", "一次面接設定済", "一次面接実施済", 
        "二次面接設定済", "二次面接実施済", "最終面接設定済", "最終面接実施済",
        "内定済", "入社承諾済", "不合格", "辞退"
    ],
    "合否": ["", "合格", "不合格", "辞退"], # 各選考段階の合否用
    "内定ステータス": ["", "内定通知済", "内定承諾", "内定辞退"]
}

def initialize_data_file():
    if not os.path.exists(DATA_FILE) or os.stat(DATA_FILE).st_size == 0:
        with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(HEADERS)

def load_data():
    initialize_data_file()
    with open(DATA_FILE, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        return list(reader)

def save_data(data):
    with open(DATA_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=HEADERS)
        writer.writeheader()
        writer.writerows(data)

def generate_candidate_id(data):
    if not data:
        return 1
    max_id = 0
    for row in data:
        try:
            if row.get("候補者ID") and row["候補者ID"].isdigit():
                max_id = max(max_id, int(row["候補者ID"]))
        except ValueError:
            continue
    return max_id + 1

def get_candidate_by_id(candidate_id):
    candidates = load_data()
    for candidate in candidates:
        if candidate["候補者ID"] == str(candidate_id):
            return candidate
    return None

def update_candidate(updated_candidate):
    candidates = load_data()
    for i, candidate in enumerate(candidates):
        if candidate["候補者ID"] == updated_candidate["候補者ID"]:
            candidates[i] = updated_candidate
            save_data(candidates)
            return True
    return False

def delete_candidate(candidate_id):
    candidates = load_data()
    original_count = len(candidates)
    candidates = [c for c in candidates if c["候補者ID"] != str(candidate_id)]
    if len(candidates) < original_count:
        save_data(candidates)
        return True
    return False

def get_summary_data():
    candidates = load_data()

    summary = {
        "応募(書類選考)": {"総人数": 0, "合格者数": 0, "不合格者数": 0, "移行率": 0},
        "一次面接": {"総人数": 0, "合格者数": 0, "不合格者数": 0, "移行率": 0},
        "二次面接": {"総人数": 0, "合格者数": 0, "不合格者数": 0, "移行率": 0},
        "最終面接": {"総人数": 0, "合格者数": 0, "不合格者数": 0, "移行率": 0},
        "内定承諾": {"総人数": 0, "合格者数": 0, "不合格者数": 0, "移行率": 0},
    }

    # 応募(書類選考)を統合
    summary["応募(書類選考)"]["総人数"] = len(candidates)
    summary["応募(書類選考)"]["合格者数"] = sum(1 for c in candidates if c["書類選考_合否"] == "合格")
    summary["応募(書類選考)"]["不合格者数"] = sum(1 for c in candidates if c["書類選考_合否"] == "不合格")
    if summary["応募(書類選考)"]["総人数"] > 0:
        summary["応募(書類選考)"]["移行率"] = (summary["応募(書類選考)"]["合格者数"] / summary["応募(書類選考)"]["総人数"]) * 100

    # 一次面接
    summary["一次面接"]["総人数"] = sum(1 for c in candidates if c["一次面接_合否"] != "")
    summary["一次面接"]["合格者数"] = sum(1 for c in candidates if c["一次面接_合否"] == "合格")
    summary["一次面接"]["不合格者数"] = sum(1 for c in candidates if c["一次面接_合否"] == "不合格")
    if summary["一次面接"]["総人数"] > 0:
        summary["一次面接"]["移行率"] = (summary["一次面接"]["合格者数"] / summary["一次面接"]["総人数"]) * 100

    # 二次面接
    summary["二次面接"]["総人数"] = sum(1 for c in candidates if c["二次面接_合否"] != "")
    summary["二次面接"]["合格者数"] = sum(1 for c in candidates if c["二次面接_合否"] == "合格")
    summary["二次面接"]["不合格者数"] = sum(1 for c in candidates if c["二次面接_合否"] == "不合格")
    if summary["二次面接"]["総人数"] > 0:
        summary["二次面接"]["移行率"] = (summary["二次面接"]["合格者数"] / summary["二次面接"]["総人数"]) * 100

    # 最終面接
    summary["最終面接"]["総人数"] = sum(1 for c in candidates if c["最終面接_合否"] != "")
    summary["最終面接"]["合格者数"] = sum(1 for c in candidates if c["最終面接_合否"] == "合格")
    summary["最終面接"]["不合格者数"] = sum(1 for c in candidates if c["最終面接_合否"] == "不合格")
    if summary["最終面接"]["総人数"] > 0:
        summary["最終面接"]["移行率"] = (summary["最終面接"]["合格者数"] / summary["最終面接"]["総人数"]) * 100

    # 内定承諾
    summary["内定承諾"]["総人数"] = sum(1 for c in candidates if c["内定ステータス"] != "")
    summary["内定承諾"]["合格者数"] = sum(1 for c in candidates if c["内定ステータス"] == "内定承諾")
    summary["内定承諾"]["不合格者数"] = sum(1 for c in candidates if c["内定ステータス"] == "内定辞退")
    if summary["内定承諾"]["総人数"] > 0:
        summary["内定承諾"]["移行率"] = (summary["内定承諾"]["合格者数"] / summary["内定承諾"]["総人数"]) * 100
    else:
        summary["内定承諾"]["移行率"] = 0

    # 面接予約状況 (変更なし)
    interview_status = {
        "未予約者数": 0,
        "直近1週間で予約完了人数": 0
    }
    interview_status["未予約者数"] = sum(
        1 for c in candidates 
        if (c["現在のステータス"] == "一次面接設定済" and not c["一次面接_実施日"]) or \
           (c["現在のステータス"] == "二次面接設定済" and not c["二次面接_実施日"]) or \
           (c["現在のステータス"] == "最終面接設定済" and not c["最終面接_実施日"])
    )

    today = datetime.now().date()
    one_week_ago = today - timedelta(days=7)
    for c in candidates:
        for date_field in ["書類選考_実施日", "一次面接_実施日", "二次面接_実施日", "最終面接_実施日"]:
            if c.get(date_field) and c[date_field]: # 空文字列も考慮
                try:
                    event_date = datetime.strptime(c[date_field], "%Y-%m-%d").date()
                    if one_week_ago <= event_date <= today:
                        interview_status["直近1週間で予約完了人数"] += 1
                except ValueError:
                    pass # 日付フォーマットが不正な場合はスキップ

    # 累計入社承諾者数 (変更なし)
    total_accepted_offers = sum(1 for c in candidates if c["内定ステータス"] == "内定承諾")

    return summary, interview_status, total_accepted_offers


def get_analysis_data():
    candidates = load_data()
    
    # 地域別集計
    region_counts = defaultdict(int)
    for c in candidates:
        region_counts[c.get("希望勤務地域", "不明")] += 1

    # 職種別集計
    job_counts = defaultdict(int)
    for c in candidates:
        job_counts[c.get("募集職種", "不明")] += 1

    # 月ごとの入社承諾者数 (削除)
    # monthly_accepted_offers = defaultdict(int)
    # for c in candidates:
    #     if c.get("内定ステータス") == "内定承諾" and c.get("入社予定日"):
    #         try:
    #             # 入社予定日をYYYY-MM形式に変換
    #             entry_month = datetime.strptime(c["入社予定日"], "%Y-%m-%d").strftime("%Y-%m")
    #             monthly_accepted_offers[entry_month] += 1
    #         except ValueError:
    #             pass # 日付フォーマットが不正な場合はスキップ
    
    # 月ごとのデータをソート (削除)
    # sorted_monthly_accepted_offers = sorted(monthly_accepted_offers.items())

    # 「その他」を最後にソートするヘルパー関数
    def sort_counts(counts_dict):
        other_value = counts_dict.pop("その他", None)
        # 数が多い順にソート
        sorted_items = sorted(counts_dict.items(), key=lambda item: item[1], reverse=True)
        if other_value is not None:
            sorted_items.append(("その他", other_value))
        return sorted_items

    return sort_counts(region_counts), sort_counts(job_counts)

def update_candidate_status_based_on_selection(candidate):
    # 内定ステータスが最優先
    if candidate.get("内定ステータス") == "内定承諾":
        candidate["現在のステータス"] = "入社承諾済"
    elif candidate.get("内定ステータス") == "内定辞退":
        candidate["現在のステータス"] = "辞退"
    elif candidate.get("内定ステータス") == "内定通知済":
        candidate["現在のステータス"] = "内定済"
    # 最終面接
    elif candidate.get("最終面接_合否") == "不合格":
        candidate["現在のステータス"] = "不合格"
    elif candidate.get("最終面接_合否") == "合格":
        candidate["現在のステータス"] = "内定済" # 内定通知済に移行する前提
    elif candidate.get("最終面接_実施日") and not candidate.get("最終面接_合否"):
        candidate["現在のステータス"] = "最終面接実施済"
    elif candidate.get("最終面接_評価者") and not candidate.get("最終面接_実施日"):
        candidate["現在のステータス"] = "最終面接設定済"
    # 二次面接
    elif candidate.get("二次面接_合否") == "不合格":
        candidate["現在のステータス"] = "不合格"
    elif candidate.get("二次面接_合否") == "合格":
        candidate["現在のステータス"] = "最終面接設定済"
    elif candidate.get("二次面接_実施日") and not candidate.get("二次面接_合否"):
        candidate["現在のステータス"] = "二次面接実施済"
    elif candidate.get("二次面接_評価者") and not candidate.get("二次面接_実施日"):
        candidate["現在のステータス"] = "二次面接設定済"
    # 一次面接
    elif candidate.get("一次面接_合否") == "不合格":
        candidate["現在のステータス"] = "不合格"
    elif candidate.get("一次面接_合否") == "合格":
        candidate["現在のステータス"] = "二次面接設定済"
    elif candidate.get("一次面接_実施日") and not candidate.get("一次面接_合否"):
        candidate["現在のステータス"] = "一次面接実施済"
    elif candidate.get("一次面接_評価者") and not candidate.get("一次面接_実施日"):
        candidate["現在のステータス"] = "一次面接設定済"
    # 書類選考
    elif candidate.get("書類選考_合否") == "不合格":
        candidate["現在のステータス"] = "不合格"
    elif candidate.get("書類選考_合否") == "合格":
        candidate["現在のステータス"] = "一次面接設定済"
    elif candidate.get("書類選考_実施日") and not candidate.get("書類選考_合否"):
        candidate["現在のステータス"] = "書類選考中" # 書類選考実施済とみなす
    # 応募
    elif candidate.get("応募日"):
        candidate["現在のステータス"] = "応募"

    return candidate

def export_data_to_csv():
    candidates = load_data()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    export_filename = f"recruitment_data_export_{timestamp}.csv"
    export_path = os.path.join(os.path.dirname(__file__), export_filename)

    try:
        with open(export_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=HEADERS)
            writer.writeheader()
            writer.writerows(candidates)
        return True, export_filename
    except Exception as e:
        return False, f"データの書き出しに失敗しました: {e}"