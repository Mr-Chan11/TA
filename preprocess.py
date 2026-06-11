# -*- coding: utf-8 -*-
"""
전처리 스크립트: data/raw/의 원본(공공데이터포털)을 분석용 tidy CSV로 변환함.
실행: python preprocess.py
출력: data/*.csv (UTF-8)
"""
import pandas as pd
from openpyxl import load_workbook

RAW = "data/raw"
OUT = "data"

# ---------------------------------------------------------------
# 1. 2024 CSV 3종: CP949 → UTF-8 변환 후 그대로 저장 (이미 tidy 형태)
# ---------------------------------------------------------------
csv_map = {
    "한국도로교통공단_도로종류별_기상상태별_교통사고_통계_20241231.csv": "weather_roadtype_2024.csv",
    "한국도로교통공단_노면상태별_교통사고_통계_20241231.csv": "surface_2024.csv",
    "한국도로교통공단_사고유형별_교통사고_통계_20241231.csv": "accident_type_2024.csv",
}
for src, dst in csv_map.items():
    df = pd.read_csv(f"{RAW}/{src}", encoding="cp949")
    df.to_csv(f"{OUT}/{dst}", index=False, encoding="utf-8-sig")
    print(f"[OK] {dst}: {df.shape[0]}행 x {df.shape[1]}열")

# ---------------------------------------------------------------
# 2. 2019 xlsx (월별 기상상태별): wide → long 변환
#    구조: 2행 헤더(기상상태 / 지표), 12행(월) 데이터
# ---------------------------------------------------------------
XLSX = f"{RAW}/도로교통공단_월별_기상상태별_노면상태별_교통사고_현황_20191231.xlsx"
wb = load_workbook(XLSX, read_only=True)


def parse_sheet(ws, n_header_meta_rows):
    """시트를 (카테고리 행들, 지표 행, 데이터 행들)로 분해해 long 포맷 생성."""
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    # 빈 행/제목 행 제거: '발생월'이 들어있는 행이 지표 헤더 행
    idx_metric = next(i for i, r in enumerate(rows) if r and "발생월" in [str(c).strip() for c in r if c])
    header_rows = rows[idx_metric - n_header_meta_rows: idx_metric]  # 카테고리 행(들)
    metric_row = rows[idx_metric]
    data_rows = [r for r in rows[idx_metric + 1:] if r and r[1] is not None]

    # 카테고리 행은 병합 셀 때문에 빈칸이 많음 → forward fill
    filled_headers = []
    for hr in header_rows:
        filled, last = [], None
        for c in hr:
            if c is not None and str(c).strip() != "":
                last = str(c).strip()
            filled.append(last)
        filled_headers.append(filled)

    records = []
    for r in data_rows:
        month = int(str(r[1]).strip())
        for j in range(2, len(metric_row)):
            metric = metric_row[j]
            if metric is None:
                continue
            cats = [fh[j] for fh in filled_headers]
            if any(c is None for c in cats) or "합계" in cats:
                continue
            val = r[j] if j < len(r) and r[j] is not None else 0
            records.append([month] + cats + [str(metric).strip(), val])
    return records


# 시트1: 기상상태별_월별 (카테고리 1단: 기상상태)
ws = wb["기상상태별_월별"]
recs = parse_sheet(ws, n_header_meta_rows=1)
df_w = pd.DataFrame(recs, columns=["월", "기상상태", "지표", "값"])
df_w = df_w.pivot_table(index=["월", "기상상태"], columns="지표", values="값", aggfunc="sum").reset_index()
df_w.columns.name = None
df_w.to_csv(f"{OUT}/monthly_weather_2019.csv", index=False, encoding="utf-8-sig")
print(f"[OK] monthly_weather_2019.csv: {df_w.shape[0]}행")

# 시트2: 노면상태별_월별 (카테고리 2단: 포장구분 + 노면상태)
ws = wb["노면상태별_월별"]
recs = parse_sheet(ws, n_header_meta_rows=2)
df_s = pd.DataFrame(recs, columns=["월", "포장구분", "노면상태", "지표", "값"])
df_s = df_s.pivot_table(index=["월", "포장구분", "노면상태"], columns="지표", values="값", aggfunc="sum").reset_index()
df_s.columns.name = None
df_s.to_csv(f"{OUT}/monthly_surface_2019.csv", index=False, encoding="utf-8-sig")
print(f"[OK] monthly_surface_2019.csv: {df_s.shape[0]}행")

print("\n전처리 완료. data/ 폴더의 CSV를 앱에서 사용함.")
