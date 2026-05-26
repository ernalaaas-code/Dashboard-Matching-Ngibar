import pandas as pd
from database import engine
from pengolahan_duplikasi import process_deduplication
from pengolahan_matching import process_matching_file


def load_data_from_db():
    df_base = pd.read_sql("SELECT * FROM data_base", engine)
    df_target = pd.read_sql("SELECT * FROM data_target", engine)
    return df_base, df_target


def run_monitoring():
    df_base, df_target = load_data_from_db()

    df_base_deduplicated, df_duplicates_info = process_deduplication(df_base)

    df_match, total_target = process_matching_file(
        df_target=df_target,
        df_base_deduplicated=df_base_deduplicated
    )

    duplicates_count = len(df_duplicates_info)
    matched_count = len(df_match)
    not_filled_count = max(total_target - matched_count, 0)

    score_88_matches = df_match[df_match["final_score"].round(0) == 88]
    score_88_count = len(score_88_matches)

    df_duplicates_display = pd.DataFrame()
    if duplicates_count > 0:
        df_duplicates_display = df_duplicates_info[
            [
                "baris_dihapus",
                "baris_referensi",
                "nama_dihapus",
                "nama_referensi",
                "skor_kemiripan",
                "duplicate_reason"
            ]
        ].copy()

        df_duplicates_display.columns = [
            "Baris Dihapus",
            "Baris Referensi",
            "Nama Dihapus",
            "Nama Referensi",
            "Skor (%)",
            "Alasan"
        ]

        df_duplicates_display.index = range(1, len(df_duplicates_display) + 1)

    df_score_88_display = pd.DataFrame()
    if score_88_count > 0:
        df_score_88_display = score_88_matches[
            [
                "target_nama",
                "target_email",
                "matched_nama",
                "matched_email",
                "match_method",
                "final_score"
            ]
        ].copy()

        df_score_88_display.columns = [
            "Nama Usaha",
            "Email Usaha",
            "Nama Yang Cocok",
            "Email Yang Cocok",
            "Metode Match",
            "Skor Kemiripan"
        ]

        df_score_88_display.index = range(1, len(df_score_88_display) + 1)

    df_match_display = pd.DataFrame()
    if matched_count > 0:
        df_match_display = df_match[
            ["target_nama", "matched_email", "final_score"]
        ].rename(
            columns={
                "target_nama": "Nama Usaha",
                "matched_email": "Email Usaha",
                "final_score": "Skor Kemiripan",
            }
        ).reset_index(drop=True)

        df_match_display.index = range(1, len(df_match_display) + 1)

    return {
        "df_match": df_match,
        "df_duplicates_info": df_duplicates_info,
        "matched_count": matched_count,
        "total_target": total_target,
        "not_filled_count": not_filled_count,
        "duplicates_count": duplicates_count,
        "score_88_count": score_88_count,
        "df_duplicates_display": df_duplicates_display,
        "df_score_88_display": df_score_88_display,
        "df_match_display": df_match_display,
    }