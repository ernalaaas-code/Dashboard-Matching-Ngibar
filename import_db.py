import pandas as pd
from sqlalchemy import create_engine

# =========================
# 1. Baca file Excel
# =========================
file_excel = r"D:\Kristian(66315)\hasil_fasih_api dan target.xlsx"

df = pd.read_excel(
    file_excel,
    sheet_name="Sheet1"   # ganti sesuai nama sheet
)

# Cek data
print(df.head())
print(df.columns)

# =========================
# 2. Koneksi PostgreSQL
# =========================
username = "postgres"
password = "admin3600"
host = "localhost"
port = "5432"
database = "db_monitoringngibar"

engine = create_engine(
    f"postgresql+psycopg2://{username}:{password}@{host}:{port}/{database}"
)

# =========================
# 3. Import ke PostgreSQL
# =========================
nama_tabel = "data_base"

df.to_sql(
    nama_tabel,
    engine,
    if_exists="replace",   # ganti tabel lama jika sudah ada
    index=False
)

print("Data berhasil diimport ke PostgreSQL")