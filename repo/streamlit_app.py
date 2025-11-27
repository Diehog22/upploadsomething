
import streamlit as st
import os
import pandas as pd
from pathlib import Path

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# ---- LOGIN ADMIN ----
def check_password():
    if "password_correct" not in st.session_state:
        st.session_state.password_correct = False

    if st.session_state.password_correct:
        return True

    admin_user = st.secrets.get("ADMIN_USER", "admin")
    admin_pass = st.secrets.get("ADMIN_PASS", "1234")

    st.subheader("🔐 Panel de administrador")
    user = st.text_input("Usuario")
    pw = st.text_input("Contraseña", type="password")

    if st.button("Entrar"):
        if user == admin_user and pw == admin_pass:
            st.session_state.password_correct = True
            return True
        else:
            st.error("❌ Usuario o contraseña incorrectos")

    return False

def admin_panel():
    st.title("🛠 Panel de Moderación")

    if os.path.exists("database.csv"):
        df = pd.read_csv("database.csv")
    else:
        st.warning("No hay datos aún.")
        return

    st.subheader("📸 Publicaciones")

    for index, row in df.iterrows():
        st.write("---")
        st.write(f"👤 Usuario: **{row['user']}**")
        st.write(f"💬 Comentario: {row['comment']}")

        img_path = UPLOAD_DIR / row["filename"]
        if img_path.exists():
            st.image(str(img_path), width=300)
        else:
            st.error("Imagen no encontrada")

        if st.button(f"Eliminar #{index}"):
            if img_path.exists():
                os.remove(img_path)
            df = df.drop(index)
            df.to_csv("database.csv", index=False)
            st.success("Eliminado.")
            st.experimental_rerun()

st.title("📤 Subir imagen")
user = st.text_input("Tu nombre")
comment = st.text_area("Comentario")
file = st.file_uploader("Sube una imagen", type=["png","jpg","jpeg"])

if file and user:
    filename = file.name
    save_path = UPLOAD_DIR / filename
    with open(save_path, "wb") as f:
        f.write(file.getbuffer())

    row = {"user": user, "comment": comment, "filename": filename}
    if os.path.exists("database.csv"):
        df = pd.read_csv("database.csv")
        df = df.append(row, ignore_index=True)
    else:
        df = pd.DataFrame([row])
    df.to_csv("database.csv", index=False)

    st.success("Imagen subida")

st.markdown("---")
st.subheader("Administración")
if check_password():
    admin_panel()
