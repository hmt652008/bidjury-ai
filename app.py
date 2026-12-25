import streamlit as st
from pypdf import PdfReader
from google import genai

st.set_page_config(page_title="BidJury AI by ThinkBraid", page_icon="⚖️", layout="wide")

st.title("⚖️ BidJury AI — Hội Đồng Giám Khảo Đấu Thầu Ảo")
st.caption("ThinkBraid | Distinct Minds. Stronger Intelligence. • Khác biệt tư duy. Cộng hưởng trí tuệ.")

with st.sidebar:
    st.header("⚙️ Cấu hình Hệ thống")
    api_key = st.text_input("Gemini API Key (hoặc VNPT LLM Key)", type="password")
    st.markdown("---")
    st.markdown("**Hệ sinh thái tích hợp:**")
    st.markdown("""
- VNPT SmartReader (OCR)
- VNPT eKYC (Verify)
- Multi-Agent LLM Jury
""")
    st.markdown("---")
    st.info("Đội thi ThinkBraid: 1 SV Marketing • 2 Giáo viên THCS • 1 Giáo viên AI")

def extract_pdf_text(uploaded_file, max_chars=25000):
    reader = PdfReader(uploaded_file)
    text = ""
    for idx, page in enumerate(reader.pages):
        page_text = page.extract_text() or ""
        text += f"\n[TRANG {idx+1}]\n{page_text}"
        if len(text) >= max_chars:
            break
    return text[:max_chars]

col1, col2 = st.columns(2)
with col1:
    hsmt_file = st.file_uploader("1. Tải lên Hồ sơ mời thầu (HSMT - PDF)", type=["pdf"])
with col2:
    hsdt_file = st.file_uploader("2. Tải lên Hồ sơ dự thầu bản nháp (HSDT - PDF)", type=["pdf"])

if st.button("🚀 Triệu tập Hội đồng Giám khảo AI", type="primary"):
    if not api_key:
        st.error("Vui lòng nhập API Key ở thanh bên trái.")
    elif not hsmt_file or not hsdt_file:
        st.warning("Vui lòng tải lên đầy đủ cả 2 file HSMT và HSDT.")
    else:
        with st.spinner("Đang bóc tách tài liệu và chạy song song 3 Giám khảo AI..."):
            hsmt_text = extract_pdf_text(hsmt_file)
            hsdt_text = extract_pdf_text(hsdt_file)

            client = genai.Client(api_key=api_key)
            prompt = f"""
            Bạn là Hội đồng Giám khảo Đấu thầu Ảo (BidJury AI - ThinkBraid) gồm 3 tác tử độc lập:
            1. ⚖️ Giám khảo Pháp chế: Soi lỗi mâu thuẫn số liệu, tiền bảo lãnh, thời hạn chứng chỉ, điều kiện loại trực tiếp (bắt buộc trích dẫn số trang).
            2. 📐 Giám khảo Chuyên môn (Bid Rubric): Chấm điểm HSDT dựa trên yêu cầu của HSMT theo thang điểm 100 (chia rõ từng hạng mục).
            3. 🎯 Giám khảo Phản biện (Marketing Win-Theme): Chọn 1 đoạn thuyết minh còn yếu trong HSDT và viết lại theo dạng Before vs. After cho thuyết phục hơn.

            Trình bày rõ ràng, chuyên nghiệp bằng tiếng Việt.

            --- NỘI DUNG HSMT ---
            {hsmt_text}

            --- NỘI DUNG HSDT ---
            {hsdt_text}
            """
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",                contents=prompt,
            )
            st.success("Hoàn thành phản biện từ Hội đồng Giám khảo AI!")
            st.markdown(response.text)
