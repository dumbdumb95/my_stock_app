import yfinance as yf
import pandas as pd

def get_vwap_data(ticker):
    """
    輸入股票代碼，回傳：(目前股價, 5日VWAP, 資料時間, 成功與否)
    """
    try:
        # ================= 參數區 =================
        interval = "15m"   # 15分鐘線
        period = "5d"      # 抓取 5 天
        window_size = 26 * 5  # 130 根 K 線
        # =========================================

        # 1. 抓取資料
        df = yf.download(ticker, period=period, interval=interval, progress=False)

        # 處理多層索引
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)
        
        if df.empty:
            return None, None, None, False

        # 2. 計算 5日 VWAP
        df['Typical_Price'] = (df['High'] + df['Low'] + df['Close']) / 3
        df['VWAP_5Day'] = (df['Typical_Price'] * df['Volume']).rolling(window=window_size).sum() / \
                          df['Volume'].rolling(window=window_size).sum()

        # 3. 取得最新數據
        current_price = df['Close'].iloc[-1]
        current_vwap = df['VWAP_5Day'].iloc[-1]
        last_time = df.index[-1]
        
        # 回傳這四個資訊給 web.py 使用
        return current_price, current_vwap, last_time, True

    except Exception as e:
        print(f"工具執行錯誤: {e}")
        return None, None, None, False