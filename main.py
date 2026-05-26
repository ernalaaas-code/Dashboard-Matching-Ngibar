import streamlit as st
from components.layout import setup_page, show_header
from services.monitoring_service import run_monitoring
from components.charts import show_progress_chart

setup_page()
show_header()

if "checked" not in st.session_state:
    st.session_state.checked = False

button_label = "Ulang Pengecekan" if st.session_state.checked else "Mulai Pengecekan"

clicked = st.button(button_label, key="recheck_button")

if clicked:
    st.session_state.checked = True

    with st.spinner("Memproses data usaha..."):
        try:
            result = run_monitoring()

            st.success(
                f"✓ Pengecekan selesai. Ditemukan {result['matched_count']} usaha "
                f"yang sudah mengisi Form dari total {result['total_target']} usaha."
            )

            show_progress_chart(
                result["matched_count"],
                result["not_filled_count"]
            )

            if result["duplicates_count"] > 0:
                with st.expander(f"Lihat detail {result['duplicates_count']} duplikasi yang dihapus"):
                    st.dataframe(result["df_duplicates_display"], height=400)

            if result["score_88_count"] > 0:
                st.warning(f"⚠️ Ada {result['score_88_count']} hasil matching dengan skor akhir 88.")
                with st.expander(f"Lihat detail {result['score_88_count']} baris matching skor 88"):
                    st.dataframe(result["df_score_88_display"], height=400)

            if result["matched_count"] > 0:
                st.dataframe(result["df_match_display"], height=500)
            else:
                st.info("Tidak ada hasil usaha yang sudah mengisi Form.")

        except Exception as error:
            st.error(f"Gagal memproses data: {error}")