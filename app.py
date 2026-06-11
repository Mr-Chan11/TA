# -*- coding: utf-8 -*-
"""
교통사고 치명률 인터랙티브 대시보드
- 데이터: 도로교통공단 TAAS 기반 공공데이터 (공공데이터포털)
- 핵심 질문: 사고가 '많이' 나는 조건이 아니라 '치명적인' 조건은 언제인가?
실행: streamlit run app.py
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------- 기본 설정 -----------------------------
st.set_page_config(page_title="교통사고 치명률 대시보드", page_icon="🚦", layout="wide")

COLOR_MAIN = "#D64545"   # 치명률(빨강 계열)
COLOR_SUB = "#4A6FA5"    # 사고건수(파랑 계열)
SMALL_N = 30             # 사고건수가 이보다 작으면 해석 주의 표시


@st.cache_data
def load_data():
    wr = pd.read_csv("data/weather_roadtype_2024.csv")      # 도로종류 x 기상 (2024)
    sf = pd.read_csv("data/surface_2024.csv")               # 노면상태 (2024)
    at = pd.read_csv("data/accident_type_2024.csv")         # 사고유형 (2024)
    mw = pd.read_csv("data/monthly_weather_2019.csv")       # 월 x 기상 (2019)
    ms = pd.read_csv("data/monthly_surface_2019.csv")       # 월 x 노면 (2019)
    for df in (wr, sf, at, mw, ms):
        df.columns = [c.strip().lstrip("\ufeff") for c in df.columns]
    return wr, sf, at, mw, ms


def add_fatality(df):
    """치명률(%) = 사망자수 / 사고건수 x 100"""
    out = df.copy()
    out["치명률"] = (out["사망자수"] / out["사고건수"] * 100).round(2)
    return out


def fmt(n):
    return f"{n:,.0f}"


wr, sf, at, mw, ms = load_data()

# 전국 평균 치명률 (2024, 도로종류x기상 표의 총합 기준)
TOTAL_ACC = wr["사고건수"].sum()
TOTAL_DEATH = wr["사망자수"].sum()
AVG_FATAL = TOTAL_DEATH / TOTAL_ACC * 100

# ----------------------------- 헤더 -----------------------------
st.title("🚦 교통사고 치명률 인터랙티브 대시보드")
st.caption(
    "사고가 **많이** 나는 조건이 아니라, **치명적인** 조건을 찾는다 — "
    "손상예방(injury prevention) 관점의 교통사고 데이터 탐색 도구 · "
    "자료: 도로교통공단 TAAS(공공데이터포털)"
)

tab1, tab2, tab3, tab4 = st.tabs(["📊 한눈에 보기", "🔍 위험 조건 탐색", "🎯 내 조건 위험도", "📚 데이터·방법"])

# =================================================================
# 탭 1. 한눈에 보기
# =================================================================
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("사고건수 (2024)", fmt(TOTAL_ACC) + " 건")
    c2.metric("사망자수 (2024)", fmt(TOTAL_DEATH) + " 명")
    c3.metric("부상자수 (2024)", fmt(wr[["중상자수", "경상자수", "부상신고자수"]].sum().sum()) + " 명")
    c4.metric("평균 치명률", f"{AVG_FATAL:.2f} %", help="사망자수 ÷ 사고건수 × 100")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.subheader("사고유형별 사망자 분포 (2024)")
        fig = px.treemap(
            at, path=["사고유형대분류", "사고유형"], values="사망자수",
            color="사고유형대분류",
            color_discrete_sequence=px.colors.qualitative.Set2,
        )
        fig.update_layout(margin=dict(t=10, l=0, r=0, b=0), height=380)
        st.plotly_chart(fig, width="stretch")
        st.caption("면적 = 사망자수. '차대사람-횡단중'과 '차량단독' 사고의 비중에 주목.")

    with right:
        st.subheader("월별 사고건수·사망자수 추이 (2019)")
        m = mw.groupby("월", as_index=False)[["사고건수", "사망자수"]].sum()
        fig = go.Figure()
        fig.add_bar(x=m["월"], y=m["사고건수"], name="사고건수", marker_color=COLOR_SUB, opacity=0.6)
        fig.add_trace(go.Scatter(x=m["월"], y=m["사망자수"], name="사망자수",
                                 yaxis="y2", mode="lines+markers", line=dict(color=COLOR_MAIN, width=3)))
        fig.update_layout(
            yaxis=dict(title="사고건수"),
            yaxis2=dict(title="사망자수", overlaying="y", side="right", showgrid=False),
            xaxis=dict(title="월", dtick=1),
            legend=dict(orientation="h", y=1.12), height=380, margin=dict(t=10),
        )
        st.plotly_chart(fig, width="stretch")
        st.caption("행락철(10~11월)에 사고·사망 모두 증가하는 계절성이 확인됨.")

# =================================================================
# 탭 2. 위험 조건 탐색
# =================================================================
with tab2:
    axis = st.radio(
        "비교할 조건(축)을 선택하세요",
        ["기상상태", "노면상태", "사고유형", "도로종류 × 기상 (히트맵)", "월 × 기상 (2019)"],
        horizontal=True,
    )
    st.divider()

    if axis == "기상상태":
        d = add_fatality(wr.groupby("기상상태", as_index=False)[["사고건수", "사망자수"]].sum())
        d = d.sort_values("치명률", ascending=False)
        base_label, base = "맑음", d.loc[d["기상상태"] == "맑음", "치명률"].iloc[0]
        cat_col = "기상상태"
    elif axis == "노면상태":
        d = add_fatality(sf).sort_values("치명률", ascending=False)
        base_label, base = "건조", d.loc[d["노면상태"] == "건조", "치명률"].iloc[0]
        cat_col = "노면상태"
    elif axis == "사고유형":
        d = add_fatality(at.groupby("사고유형대분류", as_index=False)[["사고건수", "사망자수"]].sum())
        d = d.sort_values("치명률", ascending=False)
        base_label, base = "차대차", d.loc[d["사고유형대분류"] == "차대차", "치명률"].iloc[0]
        cat_col = "사고유형대분류"
    elif axis == "도로종류 × 기상 (히트맵)":
        d = None
    else:
        d = None

    if d is not None:
        col_a, col_b = st.columns([3, 2])
        with col_a:
            fig = go.Figure()
            fig.add_bar(x=d[cat_col], y=d["치명률"], name="치명률(%)", marker_color=COLOR_MAIN)
            fig.add_hline(y=AVG_FATAL, line_dash="dash", line_color="gray",
                          annotation_text=f"전체 평균 {AVG_FATAL:.2f}%")
            fig.update_layout(title=f"{axis}별 치명률 (2024)", yaxis_title="치명률 (%)",
                              height=420, margin=dict(t=50))
            st.plotly_chart(fig, width="stretch")
        with col_b:
            st.markdown("##### 📌 자동 인사이트")
            top = d.iloc[0]
            ratio = top["치명률"] / base if base > 0 else float("nan")
            st.markdown(
                f"- 치명률이 가장 높은 조건은 **{top[cat_col]}** "
                f"({top['치명률']:.2f}%)로, 기준({base_label}, {base:.2f}%) 대비 **{ratio:.1f}배**임.\n"
                f"- 반면 사고 **건수**가 가장 많은 조건은 "
                f"**{d.sort_values('사고건수', ascending=False).iloc[0][cat_col]}**임 → "
                f"'자주 발생'과 '치명적'은 다른 문제임."
            )
            small = d[d["사고건수"] < SMALL_N]
            if len(small):
                st.warning(f"⚠️ 사고건수 {SMALL_N}건 미만 조건({', '.join(small[cat_col])})은 해석에 주의가 필요함.")
            st.dataframe(
                d[[cat_col, "사고건수", "사망자수", "치명률"]].reset_index(drop=True),
                width="stretch", hide_index=True,
            )

    elif axis == "도로종류 × 기상 (히트맵)":
        d = add_fatality(wr)
        pv = d.pivot(index="도로종류", columns="기상상태", values="치명률")
        order_r = d.groupby("도로종류")["치명률"].mean().sort_values(ascending=False).index
        order_c = ["맑음", "흐림", "비", "눈", "안개", "기타/불명"]
        pv = pv.reindex(index=order_r, columns=[c for c in order_c if c in pv.columns])
        fig = px.imshow(pv, text_auto=".1f", color_continuous_scale="Reds", aspect="auto",
                        labels=dict(color="치명률(%)"))
        fig.update_layout(title="도로종류 × 기상상태 치명률 히트맵 (2024)", height=480, margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
        n_pv = d.pivot(index="도로종류", columns="기상상태", values="사고건수").reindex(index=order_r)
        st.caption("⚠️ 색이 진해도 사고건수가 적은 칸(예: 안개)은 변동성이 큼. 아래 건수 표와 함께 해석할 것.")
        with st.expander("셀별 사고건수 보기"):
            st.dataframe(n_pv, width="stretch")

    else:  # 월 × 기상 (2019)
        d = add_fatality(mw)
        pv = d.pivot(index="기상상태", columns="월", values="치명률")
        order_r = ["안개", "눈", "비", "흐림", "기타/불명", "맑음"]
        pv = pv.reindex(index=[r for r in order_r if r in pv.index])
        fig = px.imshow(pv, text_auto=".1f", color_continuous_scale="Reds", aspect="auto",
                        labels=dict(color="치명률(%)"))
        fig.update_layout(title="월 × 기상상태 치명률 히트맵 (2019)", height=420, margin=dict(t=50))
        st.plotly_chart(fig, width="stretch")
        st.caption("빈 칸은 해당 월에 사고가 없었던 조건. 겨울·환절기 안개/눈 조건의 치명률 변동에 주목.")

# =================================================================
# 탭 3. 내 조건 위험도
# =================================================================
with tab3:
    st.subheader("조건을 선택하면 과거 통계 기반 치명률 등급을 알려드립니다")
    st.caption("※ 머신러닝 예측이 아닌 2024년 실측 통계 조회 기반임 (방법론은 '데이터·방법' 탭 참고)")

    c1, c2 = st.columns(2)
    road = c1.selectbox("도로 종류", sorted(wr["도로종류"].unique()))
    weather = c2.selectbox("기상 상태", ["맑음", "흐림", "비", "눈", "안개", "기타/불명"])

    row = add_fatality(wr[(wr["도로종류"] == road) & (wr["기상상태"] == weather)])

    if row.empty or row["사고건수"].iloc[0] == 0:
        st.info("해당 조건의 사고 기록이 없습니다.")
    else:
        r = row.iloc[0]
        ratio = r["치명률"] / AVG_FATAL
        # 등급: 전체 42개 조건 중 백분위
        all_f = add_fatality(wr)["치명률"]
        pct = (all_f < r["치명률"]).mean() * 100
        grade = "🔴 높음" if pct >= 70 else ("🟡 보통" if pct >= 30 else "🟢 낮음")

        m1, m2, m3 = st.columns(3)
        m1.metric("이 조건의 치명률", f"{r['치명률']:.2f} %")
        m2.metric("전체 평균 대비", f"{ratio:.1f} 배",
                  delta=f"{r['치명률'] - AVG_FATAL:+.2f} %p", delta_color="inverse")
        m3.metric("위험 등급", grade, help=f"42개 조건 조합 중 상위 {100 - pct:.0f}% 수준")

        # 게이지 차트
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=r["치명률"],
            number=dict(suffix=" %"),
            gauge=dict(
                axis=dict(range=[0, max(all_f.max(), r["치명률"]) * 1.05]),
                bar=dict(color=COLOR_MAIN),
                threshold=dict(line=dict(color="gray", width=3), value=AVG_FATAL),
            ),
            title=dict(text=f"{road} · {weather} 치명률 (회색선 = 전체 평균)"),
        ))
        fig.update_layout(height=300, margin=dict(t=60, b=10))
        st.plotly_chart(fig, width="stretch")

        st.markdown(
            f"- 2024년 **{road} · {weather}** 조건에서 사고 **{fmt(r['사고건수'])}건**, "
            f"사망 **{fmt(r['사망자수'])}명**이 발생했음.\n"
            f"- 사고 100건당 사망자가 약 **{r['치명률']:.1f}명**으로, "
            f"전체 평균({AVG_FATAL:.2f}%)의 **{ratio:.1f}배** 수준임."
        )
        if r["사고건수"] < SMALL_N:
            st.warning(f"⚠️ 이 조건의 사고건수는 {fmt(r['사고건수'])}건으로 표본이 작아 치명률 변동성이 큼. 참고용으로만 해석할 것.")

# =================================================================
# 탭 4. 데이터·방법
# =================================================================
with tab4:
    st.subheader("데이터 출처")
    st.markdown(
        """
| 데이터 | 기준연도 | 출처 | 비고 |
|---|---|---|---|
| 도로종류별 기상상태별 교통사고 통계 | 2024 | 공공데이터포털 (도로교통공단 TAAS) | 탭①②③ 핵심 데이터 |
| 노면상태별 교통사고 통계 | 2024 | 공공데이터포털 (도로교통공단 TAAS) | 탭② |
| 사고유형별 교통사고 통계 | 2024 | 공공데이터포털 (도로교통공단 TAAS) | 탭①② |
| 월별 기상상태별·노면상태별 사고 현황 | 2019 | 공공데이터포털 (도로교통공단 TAAS) | 월별 자료는 2019년분만 공개되어 사용 |

- 경찰 조사·처리 사고 중 인적 피해가 있는 사고만 집계된 자료임.
- **사망**: 사고 발생 30일 이내 사망 / **치명률** = 사망자수 ÷ 사고건수 × 100.
        """
    )
    st.subheader("왜 '사고건수'가 아니라 '치명률'인가")
    st.markdown(
        """
- 사고 **건수**는 통행량(노출)에 비례하므로 "맑은 날 사고가 가장 많다"는 착시를 만듦.
- **치명률**은 '사고가 났을 때 얼마나 치명적인가'를 보여주어, 통행량 보정 없이도
  조건 간 위험 특성을 비교할 수 있는 손상예방 관점의 지표임.
        """
    )
    st.subheader("한계")
    st.markdown(
        """
- 집계 통계 기반이므로 개별 사고 요인(속도, 음주 등)은 반영 불가함.
- 통행량(노출) 데이터가 없어 '사고 발생 확률' 자체는 산출할 수 없음.
- 사고건수가 적은 조건(예: 안개)의 치명률은 변동성이 커 해석에 주의가 필요함.
- 월별 자료(2019)와 연간 자료(2024)의 기준연도가 달라 직접 비교는 지양함.
        """
    )
    st.caption("인터랙티브 데이터 사이언스 학기 프로젝트 · 데이터: 도로교통공단 TAAS / 공공데이터포털")
