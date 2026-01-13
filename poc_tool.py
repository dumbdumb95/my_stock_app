# 檔案名稱：poc_tool.py
import yfinance as yf
import pandas as pd
import numpy as np

def get_poc_analysis(ticker):
    try:
        interval = "15m"
        period = "5d"
        bins = 50 

        df = yf.download(ticker, period=period, interval=interval, progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        
        if df.empty:
            return None, None, None, None, None, None, False

        price_data = df['Close']
        volume_data = df['Volume']

        # 1. 計算成交量分布
        hist, bin_edges = np.histogram(price_data, bins=bins, weights=volume_data)
        total_volume = hist.sum()

        # 2. 找出 POC
        max_vol_index = hist.argmax()
        poc_price = (bin_edges[max_vol_index] + bin_edges[max_vol_index + 1]) / 2
        max_volume = hist[max_vol_index]

        # 3. 整理完整的直方圖數據 (所有 50 個區間)
        all_profile_data = []
        for i in range(len(hist)):
            price_mid = (bin_edges[i] + bin_edges[i+1]) / 2
            percentage = (hist[i] / total_volume) * 100
            all_profile_data.append({
                "價格": round(price_mid, 2),
                "成交量佔比(%)": round(percentage, 2)
            })
        
        # 轉成 DataFrame 方便繪圖
        hist_df = pd.DataFrame(all_profile_data)

        current_price = df['Close'].iloc[-1]
        
        signal = "Neutral"
        desc = "價格與籌碼區重疊"
        if current_price > poc_price * 1.005:
            signal = "Bull"
            desc = "股價在籌碼密集區之上"
        elif current_price < poc_price * 0.995:
            signal = "Bear"
            desc = "股價在籌碼密集區之下"

        # 回傳 7 個變數：目前價, POC價, 最大量, 訊號, 描述, 完整歷史數據表, 成功布林值
        return current_price, poc_price, max_volume, signal, desc, hist_df, True

    except Exception as e:
        return None, None, None, None, None, None, False