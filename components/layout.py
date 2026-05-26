import base64
import streamlit as st


def setup_page():
    st.set_page_config(
        page_title="Ngibar App",
        page_icon="🎯",
        layout="wide"
    )

    st.markdown(
        """
        <style>
            .stApp {
                background: #f5f7fb;
                color: #0f172a;
            }
            .stButton>button {
                border-radius: 0.75rem;
                padding: 0.85rem 1.25rem;
                font-weight: 600;
                background-color: #ff8c00 !important;
                color: #ffffff !important;
                border: none !important;
            }
            .stAlert {
                border-radius: 1rem;
            }
            .page-title {
                text-align: center;
                margin: 1.25rem auto 0.5rem;
                font-size: 2.5rem;
                font-weight: 700;
                color: #0f172a;
            }
            .header-description {
                background: rgba(255, 255, 255, 0.9);
                border-radius: 1rem;
                padding: 1rem 1.25rem;
                box-shadow: 0 10px 35px rgba(15, 23, 42, 0.08);
                margin: auto auto 1.5rem;
                max-width: 1200px;
            }
        </style>
        """,
        unsafe_allow_html=True
    )


def show_header():
    st.markdown(
        '<div class="page-title">Monitoring Progres Ngibar 3600</div>',
        unsafe_allow_html=True
    )

    header_path = "data/header.png"

    with open(header_path, "rb") as header_file:
        header_base64 = base64.b64encode(header_file.read()).decode("utf-8")

    st.markdown(
        f"""
        <img src="data:image/png;base64,{header_base64}"
             style="width:100%; max-width:100%; height:auto; border-radius:1rem; margin-bottom:1.25rem;" />
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class='header-description'>
            <p style='margin: 0; font-size: 1.05rem;'>
                Gunakan tombol di bawah untuk menjalankan proses monitoring.
                Berikut adalah tabel berisi daftar perusahaan yang sudah mengisi Form.
            </p>
            <p style='margin: 0.5rem 0 0 0; color: #334155;'>
                Tip: untuk melihat tabel pada layar kecil, gunakan fitur geser horizontal di dalam tabel jika tersedia.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )