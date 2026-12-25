"""Prototype Streamlit: Prediksi risiko dropout mahasiswa Jaya Jaya Institut."""
import json
from pathlib import Path

import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).parent
st.set_page_config(page_title="Jaya Jaya Institut - Risiko Dropout", page_icon="🎓", layout="wide")


@st.cache_resource
def load_assets():
    meta = json.loads((BASE / "model" / "metadata.json").read_text(encoding="utf-8"))
    return meta, joblib.load(BASE / "model" / "model_full.joblib"), joblib.load(BASE / "model" / "model_early.joblib")


@st.cache_data
def load_data():
    return pd.read_csv(BASE / "data" / "data_dashboard.csv")


meta, model_full, model_early = load_assets()
D = meta["defaults"]
COURSES = {int(k): v for k, v in meta["course_map"].items()}
LABEL_ID = {"Dropout": "Dropout (berisiko keluar)", "Graduate": "Lulus"}

st.title("🎓 Jaya Jaya Institut: Pemantauan & Prediksi Risiko Dropout")
tab_pred, tab_batch, tab_dash, tab_about = st.tabs(["Prediksi satu mahasiswa", "Prediksi massal (CSV)", "Dashboard", "Tentang model"])


def predict(model, cols, row_dict):
    X = pd.DataFrame([{c: row_dict.get(c, D[c]) for c in cols}])[cols]
    p_drop = float(model.predict_proba(X)[0][1])   # kelas 1 = Dropout, 0 = Graduate
    return {"Graduate": 1 - p_drop, "Dropout": p_drop}


def risk_band(p):
    return ("Tinggi", "🔴") if p >= 0.5 else ("Sedang", "🟠") if p >= 0.3 else ("Rendah", "🟢")


with tab_pred:
    st.subheader("Masukkan data mahasiswa")
    st.caption("Kolom yang tidak ditampilkan memakai nilai tipikal (median/modus) dari data latih.")
    mode = st.radio("Model", ["Peringatan dini (data pendaftaran + semester 1)", "Lengkap (+ semester 2)"], horizontal=True)
    early = mode.startswith("Peringatan")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("**Profil**")
        course = st.selectbox("Program studi", list(COURSES), index=list(COURSES).index(int(D["Course"])), format_func=lambda k: COURSES[k])
        age = st.number_input("Usia saat mendaftar", 16, 70, int(D["Age_at_enrollment"]))
        gender = st.selectbox("Gender", [0, 1], index=int(D["Gender"]), format_func=lambda v: "Laki-laki" if v else "Perempuan")
        attendance = st.selectbox("Kelas", [1, 0], format_func=lambda v: "Siang" if v else "Malam")
        displaced = st.selectbox("Mahasiswa perantau (displaced)", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        adm = st.slider("Nilai penerimaan (admission grade)", 90.0, 200.0, float(D["Admission_grade"]))
        prev = st.slider("Nilai kualifikasi sebelumnya", 90.0, 200.0, float(D["Previous_qualification_grade"]))
    with c2:
        st.markdown("**Keuangan**")
        fees = st.selectbox("SPP tepat waktu", [1, 0], format_func=lambda v: "Ya" if v else "Menunggak")
        debtor = st.selectbox("Berstatus debitur", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        schol = st.selectbox("Penerima beasiswa", [0, 1], format_func=lambda v: "Ya" if v else "Tidak")
        st.markdown("**Semester 1**")
        e1 = st.number_input("MK diambil (sem 1)", 0, 30, int(D["Curricular_units_1st_sem_enrolled"]))
        a1 = st.number_input("MK lulus (sem 1)", 0, 30, int(D["Curricular_units_1st_sem_approved"]))
        g1 = st.slider("Rata-rata nilai (sem 1)", 0.0, 20.0, float(D["Curricular_units_1st_sem_grade"]))
    with c3:
        st.markdown("**Semester 2**" + (" (tidak dipakai model dini)" if early else ""))
        e2 = st.number_input("MK diambil (sem 2)", 0, 30, int(D["Curricular_units_2nd_sem_enrolled"]), disabled=early)
        a2 = st.number_input("MK lulus (sem 2)", 0, 30, int(D["Curricular_units_2nd_sem_approved"]), disabled=early)
        g2 = st.slider("Rata-rata nilai (sem 2)", 0.0, 20.0, float(D["Curricular_units_2nd_sem_grade"]), disabled=early)

    row = {"Course": course, "Age_at_enrollment": age, "Gender": gender, "Daytime_evening_attendance": attendance,
           "Displaced": displaced, "Admission_grade": adm, "Previous_qualification_grade": prev,
           "Tuition_fees_up_to_date": fees, "Debtor": debtor, "Scholarship_holder": schol,
           "Curricular_units_1st_sem_enrolled": e1, "Curricular_units_1st_sem_approved": a1,
           "Curricular_units_1st_sem_grade": g1, "Curricular_units_1st_sem_evaluations": max(e1, a1)}
    if not early:
        row.update({"Curricular_units_2nd_sem_enrolled": e2, "Curricular_units_2nd_sem_approved": a2,
                    "Curricular_units_2nd_sem_grade": g2, "Curricular_units_2nd_sem_evaluations": max(e2, a2)})

    if st.button("Prediksi", type="primary"):
        model, cols = (model_early, meta["feature_cols_early"]) if early else (model_full, meta["feature_cols_full"])
        pr = predict(model, cols, row)
        band, icon = risk_band(pr["Dropout"])
        st.markdown(f"### {icon} Risiko dropout: **{pr['Dropout']*100:.0f}%** ({band})")
        st.plotly_chart(px.bar(x=[LABEL_ID[k] for k in pr], y=[v * 100 for v in pr.values()],
                               labels={"x": "", "y": "Probabilitas (%)"}, color=list(pr), 
                               color_discrete_map={"Dropout": "#c0392b", "Graduate": "#2e8b57"}),
                        width="stretch")
        if band != "Rendah":
            st.warning("Disarankan: bimbingan akademik, cek kondisi keuangan, dan tinjau beban mata kuliah semester berikutnya.")
        else:
            st.success("Risiko rendah. Tetap pantau capaian akademik tiap semester.")

with tab_batch:
    st.subheader("Prediksi massal")
    st.caption("Unggah CSV dengan kolom seperti dataset asli (pemisah `;` atau `,`). Kolom `Status` tidak wajib.")
    up = st.file_uploader("File CSV", type="csv")
    if up is not None:
        raw = pd.read_csv(up, sep=None, engine="python")
        cols_full = meta["feature_cols_full"]
        miss = [c for c in cols_full if c not in raw.columns]
        use_early = bool(miss) and all(c in raw.columns for c in meta["feature_cols_early"])
        if miss and not use_early:
            st.error(f"Kolom wajib tidak ada: {miss[:8]}...")
        else:
            model, cols = (model_early, meta["feature_cols_early"]) if use_early else (model_full, cols_full)
            if use_early:
                st.info("Kolom semester 2 tidak ada, memakai model peringatan dini.")
            p = model.predict_proba(raw[cols])[:, 1]   # kelas 1 = Dropout
            out = raw.copy()
            out["risiko_dropout"] = p.round(3)
            out["kategori_risiko"] = pd.cut(p, [-1, .3, .5, 2], labels=["Rendah", "Sedang", "Tinggi"])
            st.dataframe(out.sort_values("risiko_dropout", ascending=False), width="stretch")
            st.download_button("Unduh hasil", out.to_csv(index=False).encode(), "hasil_prediksi.csv", "text/csv")

with tab_dash:
    st.subheader("Dashboard pemantauan performa mahasiswa")
    df = load_data()
    df["Dropout"] = (df["Status"] == "Dropout").astype(int)
    f1, f2 = st.columns(2)
    sel_course = f1.multiselect("Program studi", sorted(df["Course_name"].dropna().unique()))
    sel_gender = f2.multiselect("Gender", ["Perempuan", "Laki-laki"])
    d = df.copy()
    if sel_course:
        d = d[d["Course_name"].isin(sel_course)]
    if sel_gender:
        d = d[d["Gender"].map({0: "Perempuan", 1: "Laki-laki"}).isin(sel_gender)]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Jumlah mahasiswa", f"{len(d):,}")
    k2.metric("Rasio dropout", f"{d['Dropout'].mean()*100:.1f}%")
    k3.metric("Rasio lulus", f"{(d['Status']=='Graduate').mean()*100:.1f}%")
    k4.metric("Risiko tinggi (model dini ≥50%)", f"{(d['risk_early']>=0.5).sum():,}")
    a, b = st.columns(2)
    cr = d.groupby("Course_name")["Dropout"].agg(["mean", "size"]).reset_index().sort_values("mean")
    a.plotly_chart(px.bar(cr, x="mean", y="Course_name", orientation="h", title="Rasio dropout per program studi",
                          labels={"mean": "Rasio dropout", "Course_name": ""}, color_discrete_sequence=["#c0392b"]), width="stretch")
    stt = d["Status"].value_counts().reset_index()
    b.plotly_chart(px.pie(stt, names="Status", values="count", title="Komposisi status", hole=.5,
                          color="Status", color_discrete_map={"Dropout": "#c0392b", "Enrolled": "#e1a100", "Graduate": "#2e8b57"}), width="stretch")
    c, e = st.columns(2)
    d["Tunggakan SPP"] = d["Tuition_fees_up_to_date"].map({1: "Lunas", 0: "Menunggak"})
    r1 = d.groupby("Tunggakan SPP")["Dropout"].mean().reset_index()
    c.plotly_chart(px.bar(r1, x="Tunggakan SPP", y="Dropout", title="Dropout menurut status SPP", labels={"Dropout": "Rasio dropout"},
                          color_discrete_sequence=["#2c7fb8"]), width="stretch")
    d["MK lulus sem 1"] = pd.cut(d["Curricular_units_1st_sem_approved"], [-1, 0, 2, 4, 6, 100], labels=["0", "1-2", "3-4", "5-6", ">6"])
    r2 = d.groupby("MK lulus sem 1", observed=True)["Dropout"].mean().reset_index()
    e.plotly_chart(px.bar(r2, x="MK lulus sem 1", y="Dropout", title="Dropout menurut jumlah MK lulus semester 1",
                          labels={"Dropout": "Rasio dropout"}, color_discrete_sequence=["#c0392b"]), width="stretch")
    st.markdown("**Mahasiswa dengan risiko tertinggi (model peringatan dini)**")
    top = d.sort_values("risk_early", ascending=False).head(20)[["Course_name", "Age_at_enrollment", "Tuition_fees_up_to_date",
                                                               "Curricular_units_1st_sem_approved", "Status", "risk_early"]]
    st.dataframe(top.rename(columns={"risk_early": "risiko_dropout"}), width="stretch")

with tab_about:
    st.subheader("Tentang model")
    st.write(f"Algoritma terpilih: **{meta['best_model']}** (scikit-learn {meta['sklearn_version']}). Klasifikasi biner Dropout vs Graduate (mahasiswa Enrolled tidak dipakai untuk training). Data uji 20% (stratified).")
    st.dataframe(pd.DataFrame({"Model lengkap": meta["metrics_full"], "Model dini": meta["metrics_early"]}).round(3))
    st.write("Fitur terpenting: " + ", ".join(meta["top_features"]))
    st.caption("Prototype untuk membantu prioritas bimbingan, bukan keputusan akhir. Kelas minoritas dan fitur sosial perlu ditinjau agar tidak bias.")
