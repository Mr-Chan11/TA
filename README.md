# 🚦 교통사고 치명률 인터랙티브 대시보드

> 사고가 **많이** 나는 조건이 아니라, **치명적인** 조건을 찾는다.
> 인터랙티브 데이터 사이언스 학기 프로젝트

## 개요
- 도로교통공단 TAAS 기반 공공데이터(공공데이터포털)를 활용해 기상·노면·도로종류·사고유형별
  **치명률**(사망자수/사고건수)을 인터랙티브하게 탐색하는 웹 대시보드임.
- 사용자가 도로종류·기상 조건을 선택하면 해당 조건의 치명률과 위험 등급을 알려주는 기능 포함.

## 폴더 구조
```
ids_project/
├── app.py              # Streamlit 앱 본체
├── preprocess.py       # 원본 → tidy CSV 변환 스크립트 (재현용)
├── requirements.txt
└── data/
    ├── raw/            # 공공데이터포털 원본 (CP949/xlsx)
    ├── weather_roadtype_2024.csv
    ├── surface_2024.csv
    ├── accident_type_2024.csv
    ├── monthly_weather_2019.csv
    └── monthly_surface_2019.csv
```

## 로컬 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```
(원본 데이터를 다시 받았을 때만 `python preprocess.py` 재실행)

## 웹 배포 (Streamlit Community Cloud, 무료)
1. GitHub에 이 폴더 전체를 **public repo**로 업로드
   ```bash
   git init && git add . && git commit -m "IDS project"
   git branch -M main
   git remote add origin https://github.com/<아이디>/<repo이름>.git
   git push -u origin main
   ```
2. https://share.streamlit.io 접속 → GitHub 계정으로 로그인
3. **Create app** → 방금 만든 repo 선택 → Main file path: `app.py` → **Deploy**
4. 1~2분 후 `https://<앱이름>.streamlit.app` 형태의 공개 URL 발급됨

## 데이터 출처
- 한국도로교통공단_도로종류별 기상상태별 교통사고 통계 (2024) — 공공데이터포털
- 한국도로교통공단_노면상태별 교통사고 통계 (2024) — 공공데이터포털
- 한국도로교통공단_사고유형별 교통사고 통계 (2024) — 공공데이터포털
- 도로교통공단_월별 기상상태별 노면상태별 교통사고 현황 (2019) — 공공데이터포털
- 원자료: 교통사고분석시스템(TAAS, https://taas.koroad.or.kr)
