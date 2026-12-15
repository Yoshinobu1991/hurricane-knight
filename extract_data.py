import pandas as pd
import json
import re
import os

file_path = r"c:\Users\Admir\Desktop\Project\Hurricane Knight\2026颶風騎士收支明細費用表.xlsx"
roster_path = r"c:\Users\Admir\Desktop\Project\Hurricane Knight\2026一軍名單.txt"

# 讀取背號對應表
number_map = {}
if os.path.exists(roster_path):
    with open(roster_path, 'r', encoding='utf-8') as f:
        for line in f:
            parts = line.strip().split('\t')
            if len(parts) >= 2:
                num = parts[0].strip()
                name = parts[1].strip()
                if num.isdigit():
                    # 處理例外：有些名字可能有差異，例如 佘文甫 / 余文甫
                    if name == "余文甫": name = "佘文甫"
                    number_map[name] = num

xls = pd.ExcelFile(file_path)
df_players = pd.read_excel(xls, '隊費及儲值金收費紀錄')
df_games = pd.read_excel(xls, '比賽逐場費用明細')
df_team = pd.read_excel(xls, '隊費基本開銷')

# 手動加值紀錄
manual_topups = {
    "蔡允信": [
        {"date": "2026/09/01", "amount": 100},
        {"date": "2026/12/15", "amount": 2000}
    ],
    "劉信宏": [
        {"date": "2026/09/01", "amount": 2000},
        {"date": "2026/11/21", "amount": 2000}
    ],
    "莊晨鴻": [
        {"date": "2026/09/03", "amount": 1500},
        {"date": "2026/11/23", "amount": 1099}
    ],
    "顏嘉宏": [{"date": "2026/09/22", "amount": 2000}],
    "藍凱翔": [{"date": "2026/10/27", "amount": 1000}],
    "林政豪": [{"date": "2026/10/27", "amount": 2000}],
    "楊承翰": [{"date": "2026/10/27", "amount": 2000}],
    "陳麟昇": [{"date": "2026/10/29", "amount": 2000}],
    "黃浩勝": [{"date": "2026/11/10", "amount": 2000}],
    "張軒齊": [{"date": "2026/11/25", "amount": 1000}],
    "林奕傑": [{"date": "2026/11/25", "amount": 1000}]
}

# 手動隊費支出與收入紀錄 (支出為負數，收入為正數)
manual_team_expenses = [
    {"item": "2026/09/03 球棒握把布", "amount": -589},
    {"item": "2026/09/20 三峽北大球場 VS PTTPE", "amount": -50},
    {"item": "2026/10/18 八里球場 VS 紅閃電", "amount": -40},
    {"item": "2026/11/01 八里球場 VS 夢想家", "amount": -30},
    {"item": "2026/11/15 北大棒球場 VS PTT鄉民", "amount": -20},
    {"item": "2026/11/23 隊上M BALL購買", "amount": -1099},
    {"item": "2026/11/22 八里國中球場 VS TFT", "amount": 10},
    {"item": "2026/11/29 北大 VS 卡吐司", "amount": -5},
    {"item": "2026/12/13 季後賽第一輪 八里國中球場 VS 卡吐司", "amount": -5}
]

# 手動比賽紀錄
manual_games = [
    {
        "date": "9/20",
        "opponent": "VS PTTPE",
        "totalCost": 3850,
        "adultFee": 400,
        "participants": [
            {"name": "梁信勝", "fee": 400},
            {"name": "廖述博", "fee": 150},
            {"name": "吳英信", "fee": 400},
            {"name": "劉信宏", "fee": 400},
            {"name": "顏嘉宏", "fee": 400},
            {"name": "陳渝恩", "fee": 150},
            {"name": "黃浩勝", "fee": 400},
            {"name": "楊承翰", "fee": 200},
            {"name": "胡哲瑋", "fee": 100},
            {"name": "羅俊昇", "fee": 400},
            {"name": "林傳偉", "fee": 400},
            {"name": "蕭喬駿", "fee": 400}
        ]
    },
    {
        "date": "10/4",
        "opponent": "VS 宙斯",
        "totalCost": 3950,
        "adultFee": 406,
        "participants": [
            {"name": "胡哲瑋", "fee": 150},
            {"name": "林奕傑", "fee": 150},
            {"name": "陳麟昇", "fee": 406},
            {"name": "黃彥智", "fee": 406},
            {"name": "藍凱翔", "fee": 406},
            {"name": "林雍傑", "fee": 406},
            {"name": "楊承翰", "fee": 406},
            {"name": "梁信勝", "fee": 406},
            {"name": "黃浩勝", "fee": 406},
            {"name": "劉信宏", "fee": 406},
            {"name": "林政豪", "fee": 406}
        ]
    },
    {
        "date": "10/18",
        "opponent": "VS 紅閃電",
        "totalCost": 3040,
        "adultFee": 300,
        "participants": [
            {"name": "廖述博", "fee": 150},
            {"name": "林奕傑", "fee": 150},
            {"name": "顏嘉宏", "fee": 300},
            {"name": "劉信宏", "fee": 300},
            {"name": "林政豪", "fee": 300},
            {"name": "莊晨鴻", "fee": 300},
            {"name": "張軒齊", "fee": 300},
            {"name": "陳麟昇", "fee": 300},
            {"name": "胡哲瑋", "fee": 150},
            {"name": "楊承翰", "fee": 300},
            {"name": "古佳翰", "fee": 300},
            {"name": "古佳叡", "fee": 150}
        ]
    },
    {
        "date": "11/1",
        "opponent": "VS 夢想家",
        "totalCost": 3040,
        "adultFee": 320,
        "participants": [
            {"name": "陳渝恩", "fee": 150},
            {"name": "廖述博", "fee": 150},
            {"name": "莊晨鴻", "fee": 320},
            {"name": "劉信宏", "fee": 320},
            {"name": "顏嘉宏", "fee": 320},
            {"name": "林奕傑", "fee": 150},
            {"name": "古佳叡", "fee": 320},
            {"name": "蔡允信", "fee": 320},
            {"name": "徐嘉宏", "fee": 320},
            {"name": "林書楷", "fee": 160},
            {"name": "陳德光", "fee": 160},
            {"name": "陳乙嘉", "fee": 320}
        ]
    },
    {
        "date": "11/15",
        "opponent": "VS PTT鄉民",
        "totalCost": 3950,
        "adultFee": 330,
        "participants": [
            {"name": "廖述博", "fee": 150},
            {"name": "林奕傑", "fee": 150},
            {"name": "顏嘉宏", "fee": 330},
            {"name": "蔡允信", "fee": 330},
            {"name": "蕭喬駿", "fee": 330},
            {"name": "黃彥智", "fee": 330},
            {"name": "古佳叡", "fee": 330},
            {"name": "陳麟昇", "fee": 330},
            {"name": "黃浩勝", "fee": 330},
            {"name": "楊承翰", "fee": 330},
            {"name": "劉信宏", "fee": 330},
            {"name": "林政豪", "fee": 330},
            {"name": "莊晨鴻", "fee": 330}
        ]
    },
    {
        "date": "11/22",
        "opponent": "VS TFT",
        "totalCost": 3040,
        "adultFee": 275,
        "participants": [
            {"name": "廖述博", "fee": 150},
            {"name": "林奕傑", "fee": 150},
            {"name": "張軒齊", "fee": 275},
            {"name": "劉信宏", "fee": 275},
            {"name": "劉毓銘", "fee": 275},
            {"name": "林政豪", "fee": 275},
            {"name": "莊晨鴻", "fee": 275},
            {"name": "蕭喬駿", "fee": 275},
            {"name": "黃浩勝", "fee": 275},
            {"name": "藍凱翔", "fee": 275},
            {"name": "陳乙嘉", "fee": 275},
            {"name": "顏嘉宏", "fee": 275}
        ]
    },
    {
        "date": "11/29",
        "opponent": "北大 VS 卡吐司",
        "totalCost": 3950,
        "adultFee": 330,
        "participants": [
            {"name": "廖述博", "fee": 150},
            {"name": "陳麟昇", "fee": 165},
            {"name": "林政豪", "fee": 165},
            {"name": "古佳叡", "fee": 165},
            {"name": "莊晨鴻", "fee": 330},
            {"name": "劉信宏", "fee": 330},
            {"name": "張軒齊", "fee": 330},
            {"name": "蕭喬駿", "fee": 330},
            {"name": "黃浩勝", "fee": 330},
            {"name": "徐嘉宏", "fee": 330},
            {"name": "林傳偉", "fee": 330},
            {"name": "吳英信", "fee": 330},
            {"name": "蔡允信", "fee": 330},
            {"name": "陳國嵐", "fee": 330}
        ]
    },
    {
        "date": "12/13",
        "opponent": "季後賽第一輪 VS 卡吐司",
        "totalCost": 3626,
        "adultFee": 318,
        "participants": [
            {"name": "陳渝恩", "fee": 150},
            {"name": "廖述博", "fee": 150},
            {"name": "林奕傑", "fee": 150},
            {"name": "陳昱昕", "fee": 150},
            {"name": "顏嘉宏", "fee": 159},
            {"name": "林雍傑", "fee": 159},
            {"name": "黃浩勝", "fee": 159},
            {"name": "林政豪", "fee": 159},
            {"name": "梁信勝", "fee": 159},
            {"name": "劉信宏", "fee": 318},
            {"name": "劉毓銘", "fee": 318},
            {"name": "蕭喬駿", "fee": 318},
            {"name": "蔡允信", "fee": 318},
            {"name": "陳麟昇", "fee": 318},
            {"name": "莊晨鴻", "fee": 318},
            {"name": "楊承翰", "fee": 318}
        ]
    }
]

# 1. 處理球員基本資料
players = []
for index, row in df_games.iterrows():
    name = row['球員姓名']
    if pd.isna(name):
        continue
    
    initial_balance = row['比賽儲值金']
    current_balance = row['儲值金餘額']
    is_student = (initial_balance == 1500)
    
    clean_name = str(name).strip()
    
    # 查找背號
    player_number = number_map.get(clean_name, "")
    
    # 處理 Excel 中的加值紀錄
    topup_cols = [c for c in df_games.columns if '加值' in str(c)]
    topup_str = ""
    if len(topup_cols) > 0 and pd.notna(row[topup_cols[0]]):
        topup_str = str(row[topup_cols[0]]).strip()

    # 計算最終餘額
    final_balance = int(current_balance) if pd.notna(current_balance) else 0
    
    # 套用手動加值
    if clean_name in manual_topups:
        for t in manual_topups[clean_name]:
            final_balance += t["amount"]
            if topup_str:
                topup_str += "<br>"
            topup_str += f"{t['date']}               <span class='text-green-600'>${t['amount']}</span>"
    
    players.append({
        "id": index + 1,
        "name": clean_name,
        "number": player_number,
        "isStudent": is_student,
        "initialBalance": int(initial_balance) if pd.notna(initial_balance) else 0,
        "balance": final_balance,
        "topUp": topup_str
    })

# 2. 處理歷史比賽紀錄
games = []
game_columns = [col for col in df_games.columns if str(col).startswith('比賽日') or str(col).startswith('Column')]

for col in game_columns:
    col_str = str(col).replace('\n', '')
    match_title = re.search(r'比賽日(.*?)\s*[（(](.*?)[)）]', col_str)
    date_str = match_title.group(1).strip() if match_title else "未知日期"
    opponent = match_title.group(2).strip() if match_title else "未知對手"
    
    match_cost = re.search(r'總費用:\s*(\d+)', col_str)
    total_cost = int(match_cost.group(1)) if match_cost else 0
    
    participants = []
    student_count = 0
    adult_count = 0
    adult_fee = 0
    
    for index, row in df_games.iterrows():
        name = row['球員姓名']
        if pd.isna(name): continue
        
        val = row[col]
        if pd.notna(val) and val > 0:
            is_student = (row['比賽儲值金'] == 1500)
            participants.append({
                "name": str(name).strip(),
                "fee": int(val)
            })
            
            if is_student:
                student_count += 1
            else:
                adult_count += 1
                if int(val) > adult_fee:
                    adult_fee = int(val)

    if len(participants) > 0:
        games.append({
            "date": date_str,
            "opponent": opponent,
            "totalCost": int(total_cost),
            "adultFee": adult_fee,
            "participants": participants
        })

# 將手動新增的比賽加入 games，並扣除餘額
for mg in manual_games:
    games.append(mg)
    for p in mg["participants"]:
        for player in players:
            if player["name"] == p["name"]:
                player["balance"] -= p["fee"]
                break

# 排序球員： 身分(一般優先) -> 背號
def sort_player(p):
    # 學生排在後面，所以 isStudent == True 給 1, False 給 0
    role_score = 1 if p["isStudent"] else 0
    # 背號轉數字，沒有背號的給 999 墊底
    try:
        num = int(p["number"]) if p["number"] else 999
    except:
        num = 999
    return (role_score, num)

players.sort(key=sort_player)

# 3. 處理隊費 (公積金)
total_expense = df_team['收入/支出金額'].sum() if '收入/支出金額' in df_team.columns else 0
team_fund = 15000 + int(total_expense)

# 4. 處理第一分頁 (隊費及儲值金收費紀錄)
team_fee_records = []
for index, row in df_players.iterrows():
    name = row['球員姓名']
    if pd.isna(name): continue
    
    clean_name = str(name).strip()
    team_fee = int(row['隊費']) if pd.notna(row['隊費']) else 0
    stored_val = int(row['比賽儲值金']) if pd.notna(row['比賽儲值金']) else 0
    
    # 處理加值紀錄文字
    topup_str = ""
    # 套用手動加值
    if clean_name in manual_topups:
        for t in manual_topups[clean_name]:
            stored_val += t["amount"]
            if topup_str:
                topup_str += "<br>"
            topup_str += f"{t['date']}               <span class='text-green-600'>${t['amount']}</span>"
            
    status = str(row['狀態']).strip() if pd.notna(row['狀態']) else ""
    is_student = str(row.get('身分', '')).strip() == '學生'
    
    team_fee_records.append({
        "name": clean_name,
        "number": number_map.get(clean_name, ""),
        "teamFee": team_fee,
        "storedValue": stored_val,
        "topUp": topup_str,
        "status": status,
        "isStudent": is_student
    })

team_fee_records.sort(key=sort_player)

# 5. 處理第三分頁 (隊費明細)
team_expenses = []

# 動態計算：一般身分隊友繳納 1000 隊費
adult_players_count = sum(1 for p in players if not p['isStudent'])
team_fee_income = adult_players_count * 1000
team_expenses.append({
    "item": "2026/02/15 2026球隊隊費",
    "amount": team_fee_income
})

for index, row in df_team.iterrows():
    item = row['日期 / 項目']
    amount = row['收入/支出金額']
    if pd.isna(item): continue
    
    # 格式化日期：將開頭的 YYYYMMDD 改為 YYYY/MM/DD
    item_str = str(item).strip()
    item_str = re.sub(r'^(\d{4})(\d{2})(\d{2})\s*', r'\1/\2/\3 ', item_str)
    
    val = int(amount) if pd.notna(amount) else 0
    # Excel 中的支出是正數，轉為負數
    if val > 0:
        val = -val
    
    team_expenses.append({
        "item": item_str,
        "amount": val
    })

# 加入手動隊費支出與收入紀錄
for exp in manual_team_expenses:
    val = exp["amount"]
    team_expenses.append({
        "item": exp["item"],
        "amount": val
    })

data_js_content = f"// 自動生成的資料庫 (基於 Excel 解析)\nconst teamData = {json.dumps({'teamFund': team_fund, 'players': players, 'games': games, 'teamFeeRecords': team_fee_records, 'teamExpenses': team_expenses}, ensure_ascii=False, indent=4)};\n"

with open(r"c:\Users\Admir\Desktop\Project\Hurricane Knight\data.js", 'w', encoding='utf-8') as f:
    f.write(data_js_content)

print("data.js generated with numbers successfully!")
