from __future__ import annotations

import subprocess
import sys

import streamlit as st

from src import config
from src.rag_pipeline import RAGPipeline
from src.source_formatter import format_source, source_preview
from src.vector_store import VectorStore


st.set_page_config(page_title="RAG Course Assistant", page_icon="RAG", layout="wide")


@st.cache_resource
def get_pipeline() -> RAGPipeline:
    return RAGPipeline()


def index_count() -> int:
    try:
        return VectorStore().count()
    except Exception:
        return 0


def rebuild_index() -> tuple[int, str]:
    process = subprocess.run(
        [sys.executable, "scripts/build_index.py"],
        cwd=str(config.ROOT_DIR),
        capture_output=True,
        text=True,
    )
    output = (process.stdout or "") + ("\n" + process.stderr if process.stderr else "")
    get_pipeline.clear()
    return process.returncode, output


course_options = {
    "Tüm dersler": None,
    "Bioinformatics": "bioinformatics",
    "AI": "ai",
    "NLP": "nlp",
    "İş Sağlığı ve Güvenliği": "isg",
}

with st.sidebar:
    st.header("Ayarlar")
    course_label = st.selectbox("Ders", list(course_options.keys()))
    answer_language = st.selectbox("Cevap dili", ["Otomatik", "Türkçe", "English"])
    top_k = st.selectbox("Top-k", [3, 5, 8, 10], index=1)

    st.divider()
    st.subheader("Geliştirici seçenekleri")
    show_scores = st.checkbox("Kaynak skorlarını göster", value=False)
    show_extraction = st.checkbox("Extraction method göster", value=False)

    if st.button("Dokümanları yeniden indeksle"):
        with st.spinner("Dokümanlar işleniyor ve index oluşturuluyor..."):
            code, output = rebuild_index()
        if code == 0:
            st.success("Index yeniden oluşturuldu.")
        else:
            st.error("Index oluşturma başarısız.")
        with st.expander("Index çıktısı"):
            st.code(output)

st.title("RAG Course Assistant")
st.write("Ders materyallerinden kaynak göstererek cevap üreten lokal RAG uygulaması.")

count = index_count()
if count == 0:
    st.warning("ChromaDB index boş görünüyor. Soru sormadan önce sol panelden dokümanları yeniden indeksleyin veya `python scripts/build_index.py` çalıştırın.")
else:
    st.caption(f"Index kayıt sayısı: {count}")

question = st.text_area("Sorunuz", height=120, placeholder="Örn. Self-attention mekanizması nedir?")

if st.button("Cevapla", type="primary"):
    if not question.strip():
        st.warning("Lütfen bir soru yazın.")
    else:
        try:
            with st.spinner("Kaynaklar getiriliyor ve cevap üretiliyor..."):
                result = get_pipeline().answer_question(
                    question=question,
                    course_filter=course_options[course_label],
                    top_k=int(top_k),
                    answer_language=answer_language,
                )
            if result.get("error"):
                st.error(result["error"])
            st.subheader("Cevap")
            st.write(result.get("answer", ""))

            sources = result.get("sources", [])
            st.subheader("Kaynaklar")
            if not sources:
                st.info("Bu soru için kaynak bulunamadı.")
            for index, source in enumerate(sources, start=1):
                label = format_source(source, index, include_score=show_scores, include_extraction=show_extraction)
                with st.expander(label):
                    st.write(source_preview(source, 1200))
        except Exception as exc:
            st.error(f"İşlem tamamlanamadı: {exc}")
