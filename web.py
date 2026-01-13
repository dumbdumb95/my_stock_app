# 檔案名稱：web.py
import streamlit as st
import vwap_tool
import poc_tool

st.set_page_config(page_title="量化數據看板", layout="wide")
st.title("股票量價與籌碼核心數據")

st.sidebar.header("設定")
symbol = st.sidebar.text_input("股票代碼", "NVDA")
analyze_btn = st.sidebar.button("獲取數據")

if analyze_btn:
    # 執行工具
    price_v, vwap, time_v, success_v = vwap_tool.get_vwap_data(symbol)
    
    # 接收 7 個變數，其中第 6 個是 hist_df
    price_p, poc, vol, sig, desc, hist_df, success_p = poc_tool.get_poc_analysis(symbol)
    
    if success_v and success_p:
        st.subheader(f"🔍 {symbol} 關鍵價格對比")
        c1, c2, c3 = st.columns(3)
        c1.metric("目前股價", f"{price_v:.2f}")
        c2.metric("5日 VWAP", f"{vwap:.2f}", delta=round(price_v - vwap, 2))
        c3.metric("5日 POC", f"{poc:.2f}", delta=round(price_p - poc, 2))
        
        st.write("---")
        
        # 顯示直方圖
        st.subheader("📈 籌碼分佈直方圖")
        # 設定價格為 X 軸，佔比為 Y 軸
        chart_data = hist_df.set_index("價格")
        st.bar_chart(chart_data)
        
        # 輔助資訊
        st.info(f"💡 **圖表說明**：最高的柱狀代表 **POC (價格: {poc:.2f})**，即過去 5 天成交最密集的區域。")
        st.caption(f"數據更新時間: {time_v}")
        
    else:
        st.error("數據獲取失敗，請確認代碼是否正確。")