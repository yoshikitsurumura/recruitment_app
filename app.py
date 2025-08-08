from flask import Flask, render_template, request, redirect, url_for, flash, get_flashed_messages
import data_manager
from datetime import datetime, timedelta
import os # osモジュールをインポート

app = Flask(__name__)
# 環境変数からSECRET_KEYを読み込む。設定されていない場合はデフォルト値を使用（本番環境では必ず設定すること）
app.secret_key = os.environ.get('SECRET_KEY', 'your_default_secret_key_for_development') 

def validate_candidate_data(form_data, is_edit=False):
    errors = []

    # 必須項目チェック
    required_fields = ['氏名', '応募日']
    for field in required_fields:
        if not form_data.get(field):
            errors.append(f'{field}は必須項目です。')

    # 日付形式チェック
    date_fields = [
        '応募日', '書類選考_実施日', '一次面接_実施日', '二次面接_実施日',
        '最終面接_実施日', '内定回答期限', '入社予定日'
    ]
    for field in date_fields:
        date_str = form_data.get(field)
        if date_str:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                errors.append(f'{field}の形式が不正です。(YYYY-MM-DD形式で入力してください)')
    
    # その他のバリデーションルールをここに追加可能

    return errors

@app.route('/')
def index():
    candidates = data_manager.load_data()

    # フィルタリング
    status_filter = request.args.get('status_filter')
    if status_filter and status_filter != 'すべて':
        candidates = [c for c in candidates if c.get('現在のステータス') == status_filter]

    # ソート
    sort_by = request.args.get('sort_by', '応募日') # デフォルトは応募日でソート
    sort_order = request.args.get('sort_order', 'desc') # デフォルトは降順

    if sort_by in data_manager.HEADERS:
        # 日付フィールドのソートを考慮
        if '日' in sort_by or '期限' in sort_by:
            candidates.sort(key=lambda x: datetime.strptime(x.get(sort_by, '1900-01-01'), '%Y-%m-%d') if x.get(sort_by) else datetime.strptime('1900-01-01', '%Y-%m-%d'), reverse=(sort_order == 'desc'))
        else:
            candidates.sort(key=lambda x: x.get(sort_by, ''), reverse=(sort_order == 'desc'))

    # 期限が近い候補者をハイライトするためのロジック
    today = datetime.now().date()
    upcoming_threshold = today + timedelta(days=7) # 今から7日以内を「間もなく期限」とする

    for candidate in candidates:
        candidate['is_upcoming'] = False
        # 面接実施日と内定回答期限をチェック
        for date_field in ['一次面接_実施日', '二次面接_実施日', '最終面接_実施日', '内定回答期限']:
            date_str = candidate.get(date_field)
            if date_str:
                try:
                    event_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    if today <= event_date <= upcoming_threshold:
                        candidate['is_upcoming'] = True
                        break # 1つでも該当すればOK
                except ValueError:
                    pass # 日付フォーマットが不正な場合はスキップ

    return render_template('index.html', candidates=candidates, dropdown_options=data_manager.DROPDOWN_OPTIONS, selected_status=status_filter, sort_by=sort_by, sort_order=sort_order)

@app.route('/add', methods=['GET', 'POST'])
def add_candidate():
    if request.method == 'POST':
        errors = validate_candidate_data(request.form)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('add_candidate.html', dropdown_options=data_manager.DROPDOWN_OPTIONS)

        data = data_manager.load_data()
        new_candidate = {
            "候補者ID": str(data_manager.generate_candidate_id(data)),
            "氏名": request.form['氏名'],
            "応募日": request.form['応募日'],
            "応募チャネル": request.form.get('応募チャネル', ''),
            "募集職種": request.form.get('募集職種', ''),
            "希望勤務地域": request.form.get('希望勤務地域', ''),
            "現在のステータス": "応募" # 初期ステータス
        }
        
        # その他の項目は空で初期化
        for header in data_manager.HEADERS:
            if header not in new_candidate:
                new_candidate[header] = ""
        new_candidate["備考"] = request.form.get('備考', '') # 備考フィールドを追加

        data.append(new_candidate)
        data_manager.save_data(data)
        flash('候補者を追加しました。', 'success')
        return redirect(url_for('index'))
    return render_template('add_candidate.html', dropdown_options=data_manager.DROPDOWN_OPTIONS)

@app.route('/edit/<candidate_id>', methods=['GET', 'POST'])
def edit_candidate(candidate_id):
    candidate = data_manager.get_candidate_by_id(candidate_id)
    if not candidate:
        flash('候補者が見つかりません。', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        errors = validate_candidate_data(request.form, is_edit=True)
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('edit_candidate.html', candidate=candidate, headers=data_manager.HEADERS, dropdown_options=data_manager.DROPDOWN_OPTIONS, required_fields=required_fields)

        # フォームから送信されたデータを更新
        for key, value in request.form.items():
            candidate[key] = value
        
        # ステータスを自動更新
        candidate = data_manager.update_candidate_status_based_on_selection(candidate)

        if data_manager.update_candidate(candidate):
            flash('候補者情報を更新しました。', 'success')
        else:
            flash('候補者情報の更新に失敗しました。', 'error')
        return redirect(url_for('index'))

    required_fields = ['氏名', '応募日'] # 必須フィールドを定義
    return render_template('edit_candidate.html', candidate=candidate, headers=data_manager.HEADERS, dropdown_options=data_manager.DROPDOWN_OPTIONS, required_fields=required_fields)

@app.route('/delete/<candidate_id>')
def delete_candidate(candidate_id):
    if data_manager.delete_candidate(candidate_id):
        flash('候補者を削除しました。', 'success')
    else:
        flash('候補者の削除に失敗しました。', 'error')
    return redirect(url_for('index'))

@app.route('/summary')
def summary():
    summary_data, interview_status, total_accepted_offers = data_manager.get_summary_data()
    return render_template('summary.html', 
                           summary_data=summary_data, 
                           interview_status=interview_status, 
                           total_accepted_offers=total_accepted_offers)

@app.route('/analysis')
def analysis():
    region_counts, job_counts = data_manager.get_analysis_data()
    return render_template('analysis.html', 
                           region_counts=region_counts, 
                           job_counts=job_counts)


if __name__ == '__main__':
    data_manager.initialize_data_file()
    app.run(debug=False)