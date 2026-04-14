import streamlit as st
import json
import csv
import io
from datetime import date

# ── CSV 欄位 ─────────────────────────────────────────────────────────────────
FIELDNAMES = [
    "編號",
    "研習名稱",
    "活動日期",
    "活動日期_結束",
    "活動時間",
    "科目",
    "議題",
    "活動形式",
    "主辦單位",
    "狀態",
    "備註",
]

# ── 轉換邏輯 ─────────────────────────────────────────────────────────────────
def build_row(serial: str, item: dict) -> dict:
    """將一筆 JSON 資料轉為 CSV 列字典。"""
    if "error" in item:
        return {
            "編號": serial,
            "研習名稱": item.get("filename", ""),
            "活動日期": "", "活動日期_結束": "", "活動時間": "",
            "科目": "", "議題": "", "活動形式": "", "主辦單位": "",
            "狀態": "", "備註": f"讀取失敗：{item.get('error', '')}"
        }

    date_info = item.get("活動日期") or {}
    topics = item.get("議題") or []

    return {
        "編號": serial,
        "研習名稱": item.get("研習名稱", ""),
        "活動日期": date_info.get("start") or "",
        "活動日期_結束": date_info.get("end") or "",
        "活動時間": item.get("活動時間", ""),
        "科目": item.get("科目", ""),
        "議題": "、".join(topics),
        "活動形式": item.get("活動形式", ""),
        "主辦單位": item.get("主辦單位", ""),
        "狀態": item.get("狀態", "待確認"),
        "備註": item.get("備註", ""),
    }

# ── 介面設計 ─────────────────────────────────────────────────────────────────
st.set_page_config(page_title="研習資料轉檔工具", page_icon="📄", layout="centered")

st.title("📄 研習資料 JSON 轉 CSV 工具")
st.markdown("請上傳擷取好的 `.json` 檔案，系統將自動轉換為可匯入 Google Sheet 的 CSV 格式（已包含 BOM，Excel 開啟也不會亂碼）。")

# 流水號設定區塊
st.subheader("⚙️ 流水號設定")
col1, col2 = st.columns(2)
with col1:
    year_input = st.number_input("設定年份", value=date.today().year, step=1)
with col2:
    start_number = st.number_input("設定起始流水號", value=1, min_value=1, step=1)

st.divider()

# 檔案上傳區塊
uploaded_file = st.file_uploader("請上傳 extraction_results.json", type=["json"])

if uploaded_file is not None:
    try:
        data = json.load(uploaded_file)
        files = data.get("files", [])
        
        if not files:
            st.warning("⚠️ JSON 檔案中沒有任何資料（files 為空）。")
        else:
            st.success(f"✅ 成功讀取檔案！共包含 {len(files)} 筆資料。")
            
            # 準備轉換資料
            rows = []
            current_num = start_number
            for item in files:
                serial = f"{year_input}-{current_num:03d}"
                rows.append(build_row(serial, item))
                current_num += 1
            
            # 寫入記憶體中的 StringIO
            output = io.StringIO()
            writer = csv.DictWriter(output, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(rows)
            
            # 加入 BOM 避免亂碼
            csv_data = "\ufeff" + output.getvalue() 
            
            # 提供下載與預覽
            st.download_button(
                label="📥 下載 CSV 檔案",
                data=csv_data,
                file_name=f"training_{date.today().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                use_container_width=True # 讓按鈕變大比較好點
            )
            
            with st.expander("👀 點擊預覽轉換後的表格資料"):
                st.dataframe(rows)

    except Exception as e:
        st.error(f"❌ 讀取或解析 JSON 時發生錯誤：{e}")
