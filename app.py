import streamlit as st
import hashlib
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
import qrcode
from PIL import Image
import io
import base64

# ================================
# CUSTOM CSS (FULL SINKRON)
# ================================
st.markdown("""
<style>

/* ============================= */
/* GLOBAL */
/* ============================= */
body, .stApp, .main {
    background: linear-gradient(to bottom, #1e3a8a 0%, #000000 100%);
    color: #ffffff;
}

/* ============================= */
/* TABS */
/* ============================= */
.stTabs [data-baseweb="tab-list"] {
    background-color: rgba(255, 255, 255, 0.08);
    border-radius: 20px;
    padding: 6px;
    gap: 6px;
    backdrop-filter: blur(10px);
}

.stTabs [data-baseweb="tab"] {
    background-color: transparent;
    color: #ffffff;
    border-radius: 14px;
    padding: 8px 18px;
    font-weight: 500;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background: linear-gradient(45deg, #00d4ff 0%, #090979 100%);
    color: #ffffff;
}

/* ============================= */
/* TEXT INPUT */
/* ============================= */
.stTextInput input {
    background-color: rgba(255, 255, 255, 0.95);
    color: #000000 !important;
    border-radius: 12px;
    border: 2px solid rgba(0, 0, 0, 0.2);
}

.stTextInput input::placeholder {
    color: #666666;
}

.stTextInput label {
    color: #ffffff;
}

/* ============================= */
/* TEXT AREA */
/* ============================= */
.stTextArea textarea {
    background-color: rgba(255, 255, 255, 0.95);
    color: #000000 !important;
    border-radius: 15px;
    border: 2px solid rgba(0, 0, 0, 0.2);
    font-size: 16px;
    padding: 15px;
}

.stTextArea textarea::placeholder {
    color: #666666;
}

/* ============================= */
/* BUTTON */
/* ============================= */
.stButton button {
    background: linear-gradient(45deg, #ff6b6b 0%, #ee5a24 100%);
    color: #ffffff;
    border-radius: 30px;
    padding: 15px 30px;
    font-weight: bold;
}

/* ============================= */
/* FIX: CODE / HASH */
/* ============================= */
.stCode,
.stCode code {
    color: #000000 !important;
    background-color: rgba(255, 255, 255, 0.95) !important;
}

/* ============================= */
/* FIX: DOWNLOAD BUTTON */
/* ============================= */
.stDownloadButton button {
    color: #000000 !important;
    background-color: #ffffff !important;
    font-weight: 600;
}

/* ============================= */
/* FIX: FILE UPLOADER */
/* ============================= */
.stFileUploader,
.stFileUploader * {
    color: #000000 !important;
}

/* ============================= */
/* FIX: SUCCESS & ERROR */
/* ============================= */
.stSuccess,
.stSuccess div,
.stError,
.stError div {
    color: #000000 !important;
}

/* ============================= */
/* HEADER */
/* ============================= */
h1, h2, .stHeader, .stSubheader {
    color: #ffffff;
    text-align: center;
}

/* ============================= */
/* HIDE STREAMLIT HEADER */
/* ============================= */
header[data-testid="stHeader"] {
    display: none;
}

</style>
""", unsafe_allow_html=True)

# ================================
# CRYPTO FUNCTIONS (ASLI)
# ================================
def npm20221310038_generate_keys():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    return private_key, private_key.public_key()

def npm20221310038_hash_message(message):
    return hashlib.sha256(message.encode()).digest()

def npm20221310038_sign_message(private_key, message_hash):
    return private_key.sign(
        message_hash,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )

def npm20221310038_verify_signature(public_key, message_hash, signature):
    try:
        public_key.verify(
            signature,
            message_hash,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except:
        return False

def npm20221310038_generate_qr(signature):
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(base64.b64encode(signature).decode())
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white")

# ================================
# STREAMLIT APP
# ================================
tab1, tab2 = st.tabs(["Sender", "Receiver"])

# -------- SENDER --------
with tab1:
    st.header("Sender: Generate Digital Signature and QR Code")

    message = st.text_area("Enter the message to sign:")

    if st.button("Generate Keys and Sign"):
        if message:
            private_key, public_key = npm20221310038_generate_keys()
            message_hash = npm20221310038_hash_message(message)
            signature = npm20221310038_sign_message(private_key, message_hash)
            qr_img = npm20221310038_generate_qr(signature)

            st.session_state["public_key"] = public_key
            st.session_state["signature"] = signature

            st.success("Keys generated and message signed!")

            st.subheader("Hashed Message (SHA-256):")
            st.code(message_hash.hex())

            buf = io.BytesIO()
            qr_img.save(buf, format="PNG")
            st.image(buf.getvalue(), caption="QR Code of Digital Signature")

            st.download_button(
                "Download QR Code",
                data=buf.getvalue(),
                file_name="signature_qr.png",
                mime="image/png"
            )
        else:
            st.error("Please enter a message.")

# -------- RECEIVER --------
with tab2:
    st.header("Receiver: Verify Digital Signature from QR Code")

    uploaded_file = st.file_uploader("Upload QR Code Image", type=["png", "jpg", "jpeg"])
    received_message = st.text_area("Enter the received message:")
    received_hash = st.text_input("Enter the hashed message (SHA-256):")

    if st.button("Verify Signature"):
        if uploaded_file and received_message and received_hash:
            if "signature" not in st.session_state or "public_key" not in st.session_state:
                st.error("Generate signature first in Sender tab.")
            else:
                computed_hash = npm20221310038_hash_message(received_message)

                if received_hash.strip() != computed_hash.hex():
                    st.error("Hash does not match the message.")
                else:
                    st.subheader("Hashed Received Message (SHA-256):")
                    st.code(computed_hash.hex())

                    valid = npm20221310038_verify_signature(
                        st.session_state["public_key"],
                        computed_hash,
                        st.session_state["signature"]
                    )

                    if valid:
                        st.success("Signature is valid! Message is authentic.")
                    else:
                        st.error("Signature is invalid!")
        else:
            st.error("Please complete all fields.")
