import pandas as pd
import re
import rapidfuzz

# Kolom yang dipakai untuk deduplication
BASE_NAMA_COL = 'data1'
BASE_EMAIL_COL = 'email'
BASE_NIB_COL = 'data6'

# Kolom tambahan untuk deduplication
BASE_ALAMAT_COL = 'data2'


def remove_parentheses(text):
    text = str(text)
    return re.sub(r'\s*\([^)]*\)\s*', ' ', text).strip()


def clean_nama(text):
    text = remove_parentheses(text)
    text = str(text).lower()
    text = re.sub(r'[^a-z0-9 ]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def normalize_email(value):
    if pd.isna(value):
        return ''
    return str(value).strip().lower()


def normalize_nib(value):
    if pd.isna(value):
        return ''
    text = str(value).strip()
    if text.endswith('.0'):
        text = text[:-2]
    return re.sub(r'\D', '', text)


def normalize_alamat(value):
    if pd.isna(value):
        return ''
    text = str(value).lower()
    text = re.sub(r'[^a-z0-9 ]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def validate_columns(df_base):
    """Pastikan kolom yang dibutuhkan tersedia di DataFrame."""
    required_columns = [
        BASE_NAMA_COL,
        BASE_EMAIL_COL,
        BASE_NIB_COL,
        BASE_ALAMAT_COL,
    ]
    missing_columns = [col for col in required_columns if col not in df_base.columns]

    if missing_columns:
        raise ValueError(
            'Kolom berikut tidak ditemukan di data base: '
            + ', '.join(missing_columns)
        )


def get_similarity_score(name1, name2):
    """Hitung skor kemiripan antara dua teks menggunakan fuzzy matching."""
    if not name1 or not name2:
        return 0

    token_set = rapidfuzz.fuzz.token_set_ratio(name1, name2)
    token_sort = rapidfuzz.fuzz.token_sort_ratio(name1, name2)
    partial = rapidfuzz.fuzz.partial_ratio(name1, name2)
    ratio = rapidfuzz.fuzz.ratio(name1, name2)

    return round(
        (token_set * 0.35)
        + (token_sort * 0.25)
        + (partial * 0.25)
        + (ratio * 0.15),
        2,
    )


def remove_duplicates(df_base, similarity_threshold=90):
    """
    Hapus duplikasi dari df_base berdasarkan kemiripan nama dan alamat.

    Parameter
    ---------
    df_base : pandas.DataFrame
        Data base yang sudah dibaca dari database/PostgreSQL.
    similarity_threshold : int | float
        Ambang skor kemiripan untuk menandai duplikasi.

    Return
    ------
    df_deduplicated : pandas.DataFrame
        Data base setelah duplikasi dihapus.
    df_duplicates_info : pandas.DataFrame
        Informasi baris duplikasi yang dihapus.
    """
    df_base = df_base.copy()
    validate_columns(df_base)

    df_base['original_index'] = range(len(df_base))

    # Bersihkan nama, alamat, email, dan NIB
    df_base['nama_clean'] = df_base[BASE_NAMA_COL].apply(clean_nama)
    df_base['alamat_clean'] = df_base[BASE_ALAMAT_COL].apply(normalize_alamat)
    df_base['email_clean'] = df_base[BASE_EMAIL_COL].apply(normalize_email)
    df_base['nib_clean'] = df_base[BASE_NIB_COL].apply(normalize_nib)

    # Gabungan nama + alamat
    df_base['combined_clean'] = (
        df_base['nama_clean'].fillna('') + ' ' + df_base['alamat_clean'].fillna('')
    ).str.strip()

    indices_to_drop = set()
    duplicates_info = []

    names = df_base['nama_clean'].fillna('').tolist()
    addresses = df_base['alamat_clean'].fillna('').tolist()
    combined_texts = df_base['combined_clean'].fillna('').tolist()
    emails = df_base['email_clean'].fillna('').tolist()
    nibs = df_base['nib_clean'].fillna('').tolist()

    for i in range(len(df_base)):
        if i in indices_to_drop:
            continue

        for j in range(i + 1, len(df_base)):
            if j in indices_to_drop:
                continue

            name_similarity = get_similarity_score(names[i], names[j])
            address_similarity = get_similarity_score(addresses[i], addresses[j])
            combined_text_similarity = get_similarity_score(
                combined_texts[i],
                combined_texts[j],
            )

            combined_similarity = round(
                (name_similarity * 0.60)
                + (address_similarity * 0.25)
                + (combined_text_similarity * 0.15),
                2,
            )

            email_match = emails[i] != '' and emails[i] == emails[j]
            nib_match = nibs[i] != '' and nibs[i] == nibs[j]
            is_name_address_duplicate = name_similarity >= 90 and address_similarity >= 75
            is_similarity_duplicate = combined_similarity >= similarity_threshold

            is_duplicate = (
                is_similarity_duplicate
                or email_match
                or nib_match
                or is_name_address_duplicate
            )

            duplicate_reasons = []
            if is_similarity_duplicate:
                duplicate_reasons.append('Skor kemiripan tinggi')
            if email_match:
                duplicate_reasons.append('Email sama')
            if nib_match:
                duplicate_reasons.append('NIB sama')
            if is_name_address_duplicate:
                duplicate_reasons.append('Nama dan alamat sangat mirip')

            if is_duplicate:
                indices_to_drop.add(j)
                duplicates_info.append({
                    'baris_dihapus': j,
                    'baris_referensi': i,
                    'nama_dihapus': df_base.iloc[j][BASE_NAMA_COL],
                    'nama_referensi': df_base.iloc[i][BASE_NAMA_COL],
                    'alamat_dihapus': df_base.iloc[j][BASE_ALAMAT_COL],
                    'alamat_referensi': df_base.iloc[i][BASE_ALAMAT_COL],
                    'email_dihapus': df_base.iloc[j][BASE_EMAIL_COL],
                    'email_referensi': df_base.iloc[i][BASE_EMAIL_COL],
                    'skor_kemiripan': combined_similarity,
                    'nib_dihapus': df_base.iloc[j][BASE_NIB_COL],
                    'nib_referensi': df_base.iloc[i][BASE_NIB_COL],
                    'skor_nama': name_similarity,
                    'skor_alamat': address_similarity,
                    'skor_gabungan_teks': combined_text_similarity,
                    'match_email': email_match,
                    'match_nib': nib_match,
                    'duplicate_reason': ', '.join(duplicate_reasons),
                })

    df_duplicates_info = pd.DataFrame(duplicates_info)
    df_deduplicated = df_base.drop(index=list(indices_to_drop)).reset_index(drop=True)

    return df_deduplicated, df_duplicates_info


def process_deduplication(df_base, similarity_threshold=90):
    """
    Main function untuk menjalankan deduplication dari DataFrame.

    Gunakan fungsi ini setelah data base dibaca dari PostgreSQL, contoh:

        df_base = pd.read_sql('SELECT * FROM data_base', engine)
        df_deduplicated, df_removed = process_deduplication(df_base)
    """
    if not isinstance(df_base, pd.DataFrame):
        raise TypeError('Parameter df_base harus berupa pandas DataFrame, bukan path Excel.')

    df_deduplicated, df_removed = remove_duplicates(
        df_base,
        similarity_threshold=similarity_threshold,
    )

    return df_deduplicated, df_removed


if __name__ == '__main__':
    print(
        'Modul ini sekarang menerima DataFrame dari database. '\
        'Panggil process_deduplication(df_base), bukan path Excel.'
    )
