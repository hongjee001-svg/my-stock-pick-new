import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="7대 거장 마스터픽 스크리너", layout="wide")

st.title("👑 7대 거장 마스터픽 스크리너")

# CSV 파일 로드
if os.path.exists("stock_data.csv"):
    df = pd.read_csv("stock_data.csv")
    st.success(f"데이터 로드 완료! (총 {len(df)}개 종목)")
    
    # 간단한 소/중/대형주 분류 예시 화면
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("소형주 (1,000억 이하)")
        small_df = df[df["시가총액(억)"] <= 1000]
        if not small_df.empty:
            st.dataframe(small_df[["종목명", "현재가", "1개월_수익률(%)"]])
        else:
            st.write("조건에 맞는 종목 없음")
            
    with col2:
        st.subheader("중형주 (1,000억~5,000억)")
        mid_df = df[(df["시가총액(억)"] > 1000) & (df["시가총액(억)"] <= 5000)]
        if not mid_df.empty:
            st.dataframe(mid_df[["종목명", "현재가", "1개월_수익률(%)"]])
        else:
            st.write("조건에 맞는 종목 없음")
            
    with col3:
        st.subheader("대형주 (5,000억 초과)")
        large_df = df[df["시가총액(억)"] > 5000]
        if not large_df.empty:
            st.dataframe(large_df[["종목명", "현재가", "1개월_수익률(%)"]])
        else:
            st.write("조건에 맞는 종목 없음")
            
    st.markdown("---")
    st.subheader("📊 전체 종목 리스트")
    st.dataframe(df)
else:
    st.warning("⚠️ stock_data.csv 파일이 없습니다. 깃허브 Actions에서 데이터를 먼저 업데이트해 주세요!")