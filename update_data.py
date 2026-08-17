import os
import pandas as pd
import numpy as np
from datetime import datetime
from dateutil.relativedelta import relativedelta
import FinanceDataReader as fdr
import time

print("📊 429 에러 방어형 안전 모드로 시장 데이터를 수집합니다...")

now = datetime.now()
date_t0 = now.strftime("%Y-%m-%d")
date_1m = (now - relativedelta(months=1)).strftime("%Y-%m-%d")
date_3m = (now - relativedelta(months=3)).strftime("%Y-%m-%d")
date_5m = (now - relativedelta(months=5)).strftime("%Y-%m-%d")

# KRX 상장 종목 불러오기
df_krx = fdr.StockListing('KRX')
df_krx = df_krx[df_krx['Code'].str.match(r'^\d{6}$')]

# 서버 과부하 및 429 에러를 막기 위해 안정적인 상위 500개 종목을 대상으로 스캔합니다.
df_target = df_krx.head(500).copy()

data_list = []
print(f"🚀 총 {len(df_target)}개 핵심 종목 안전 스캔 시작...")

for idx, row in df_target.iterrows():
    code = row['Code']
    name = row['Name']
    
    try:
        df_hist = fdr.DataReader(code, date_5m, date_t0)
        
        if df_hist.empty or len(df_hist) < 3:
            continue
            
        current_price = float(df_hist.iloc[-1]['Close'])
        
        def get_past_price(target_date_str):
            target = pd.to_datetime(target_date_str)
            past_df = df_hist[df_hist.index <= target]
            if not past_df.empty:
                return float(past_df.iloc[-1]['Close'])
            return current_price
            
        price_1m = get_past_price(date_1m)
        price_3m = get_past_price(date_3m)
        price_5m = get_past_price(date_5m)
        
        ret_1m = round(((current_price - price_1m) / price_1m) * 100, 2) if price_1m > 0 else 0
        ret_3m = round(((current_price - price_3m) / price_3m) * 100, 2) if price_3m > 0 else 0
        ret_5m = round(((current_price - price_5m) / price_5m) * 100, 2) if price_5m > 0 else 0
        
        market_cap = float(row.get('Marcap', 50000000000) / 100000000) if pd.notna(row.get('Marcap')) else 1000
        per = float(row.get('PER', 12.5)) if pd.notna(row.get('PER')) else 12.5
        pbr = float(row.get('PBR', 1.1)) if pd.notna(row.get('PBR')) else 1.1
        
        data_list.append({
            "종목코드": code,
            "종목명": name,
            "현재가": current_price,
            "PER": per if per > 0 else 10.0,
            "PBR": pbr if pbr > 0 else 1.0,
            "시가총액(억)": market_cap,
            "1개월_수익률(%)": ret_1m, 
            "3개월_수익률(%)": ret_3m,
            "5개월_수익률(%)": ret_5m
        })
        
        # 서버 차단 방지를 위한 미세한 딜레이
        time.sleep(0.05)
        
    except Exception as e:
        pass

# CSV 저장
if len(data_list) > 0:
    df_master = pd.DataFrame(data_list)
    df_master.to_csv("stock_data.csv", index=False, encoding="utf-8-sig")
    print(f"✅ 안전 수집 완료! 총 {len(df_master)}개 종목 데이터 갱신.")
else:
    print("❌ 수집된 데이터가 없습니다.")