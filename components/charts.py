import altair as alt
import pandas as pd
import streamlit as st


def show_progress_chart(matched_count, not_filled_count):
    chart_data = pd.DataFrame({
        "status": ["Sudah Mengisi", "Belum Mengisi"],
        "count": [matched_count, not_filled_count],
    })

    total = chart_data["count"].sum()

    if total == 0:
        st.info("Belum ada data untuk ditampilkan pada chart.")
        return

    chart_data["percentage"] = (
        chart_data["count"] / total * 100
    ).round(1)

    pie_chart = alt.Chart(chart_data).mark_arc(
        innerRadius=60,
        stroke="#ffffff",
        strokeWidth=2
    ).encode(
        theta=alt.Theta(field="count", type="quantitative"),
        color=alt.Color(
            field="status",
            type="nominal",
            scale=alt.Scale(
                domain=["Sudah Mengisi", "Belum Mengisi"],
                range=["#1f77b4", "#d62728"]
            ),
            legend=alt.Legend(title="Status")
        ),
        tooltip=[
            alt.Tooltip("status:N", title="Status"),
            alt.Tooltip("count:Q", title="Jumlah"),
            alt.Tooltip("percentage:Q", title="Persentase", format=".1f")
        ]
    )

    label_chart = alt.Chart(chart_data).mark_text(
        radiusOffset=30,
        size=14,
        color="white",
        fontWeight="bold"
    ).encode(
        theta=alt.Theta(field="count", type="quantitative"),
        text=alt.Text("percentage:Q", format=".1f")
    )

    st.altair_chart(
        (pie_chart + label_chart).properties(height=400),
        width="stretch"
    )