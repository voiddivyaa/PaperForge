

import os
from dotenv import load_dotenv
load_dotenv()
import streamlit as st

from modules.pdf_parser import (
    extract_pdf,
    get_full_text,
    get_chunks
)

from modules.static_metrices import (
    calculate_metrics
)

from modules.analyzer import (
    analyze_paper,
    answer_question
)

from modules.literature import (
    search_papers,
    get_embedding
)

from modules.database import init_db, save_paper, save_chunks

# ==================================================
# INIT DB
# ==================================================
@st.cache_resource
def initialize_database():
    init_db()

initialize_database()

# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="PaperForge",
    page_icon="📚",
    layout="wide"
)


# ==================================================
# LOAD DREAMY CSS
# ==================================================

with open("style.css", "r", encoding="utf-8") as f:
    st.markdown(
        "<style>" + f.read() + "</style>",
        unsafe_allow_html=True
    )


# ==================================================
# HERO
# ==================================================

st.title("📚 PaperForge")

st.markdown(
    """
    ### AI-Powered Research Intelligence Platform

    **Understand → Analyze → Discover → Research**
    """
)


# ==================================================
# REVOLUTION
# ==================================================

st.markdown(
    """
    ## ✦ The PaperForge Revolution

    ### Research shouldn't stop at reading a paper.

    PaperForge transforms a static research paper into
    an interactive research journey.

    **Read → Understand → Analyze → Discover → Research**
    """
)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.header("⚙️ PaperForge")

    st.write(
        """
        Upload a research paper and PaperForge will
        extract static metrics, analyze the paper,
        identify potential research gaps and help
        explore related research.
        """
    )

    st.divider()

    st.caption(
        "Research Paper Intelligence Assistant"
    )


# ==================================================
# UPLOAD
# ==================================================

st.subheader("✦ Begin Your Research Journey")

st.write(
    "Upload a research paper and uncover the ideas hidden inside."
)

uploaded_file = st.file_uploader(
    "📄 Upload Research Paper",
    type=["pdf"]
)


# ==================================================
# PAPER LOADED
# ==================================================

if uploaded_file:

    # --------------------------------------------------
    # PDF PROCESSING
    # --------------------------------------------------

    pages = extract_pdf(uploaded_file)
    paper_text = get_full_text(pages)
    metrics = calculate_metrics(pages)
    chunks = get_chunks(paper_text)

    # --------------------------------------------------
    # SUCCESS
    # --------------------------------------------------

    st.success(
        f"Successfully loaded: {uploaded_file.name}"
    )


    # ==================================================
    # PAPER AT A GLANCE
    # ==================================================

    st.subheader("✦ Paper at a Glance")

    st.write(
        "A quick structural overview of your research paper."
    )


    # ==================================================
    # STATIC METRICS
    # ==================================================

    col1, col2, col3, col4 = st.columns(4)


    with col1:

        st.metric(
            "📄 Pages",
            metrics["pages"]
        )

        st.metric(
            "✍️ Words",
            metrics["words"]
        )


    with col2:

        st.metric(
            "§ Sections",
            metrics["sections"]
        )

        st.metric(
            "📚 References",
            metrics["references"]
        )


    with col3:

        st.metric(
            "🖼️ Figures",
            metrics["figures"]
        )

        st.metric(
            "▦ Tables",
            metrics["tables"]
        )


    with col4:

        st.metric(
            "🔗 Citations",
            metrics["citations"]
        )

        st.metric(
            "∑ Equations",
            metrics["equations"]
        )


    st.divider()


    # ==================================================
    # TABS
    # ==================================================

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "🔍 Paper Analysis",
            "🚨 Research Gaps",
            "📚 Research Evolution",
            "💬 Ask the Paper",
            "📄 Raw Paper"
        ]
    )


    # ==================================================
    # TAB 1 — PAPER ANALYSIS
    # ==================================================

    with tab1:
        st.subheader("🔍 Intelligent Paper Analysis")
        st.write("Understand the problem, methodology, and results of the paper (Extracted via Qwen).")

        if st.button("✦ EXTRACT STRUCTURED DATA", key="analyze", use_container_width=True):
            with st.spinner("Extracting with Qwen..."):
                analysis = analyze_paper(paper_text)
                
                if "error" in analysis:
                    st.error(analysis["error"])
                else:
                    st.session_state["analysis"] = analysis
                    st.success("Extraction complete!")
                    
                    with st.spinner("Saving chunks to PostgreSQL (pgvector)..."):
                        paper_id = save_paper(uploaded_file.name, analysis)
                        if paper_id:
                            # Generate embeddings
                            embeddings = [get_embedding(c) for c in chunks]
                            save_chunks(paper_id, chunks, embeddings)
                            st.toast("Saved to PostgreSQL Vector DB!")

        if "analysis" in st.session_state:
            ans = st.session_state["analysis"]
            
            st.markdown("### ✦ Problem Statement")
            st.write(ans.get("problem", "N/A"))
            
            st.markdown("### ✦ Methodology")
            st.write(ans.get("methodology", "N/A"))
            
            st.markdown("### ✦ Experiments")
            for exp in ans.get("experiments", []):
                st.markdown(f"- {exp}")
                
            st.markdown("### ✦ Results")
            for res in ans.get("results", []):
                st.markdown(f"- {res}")


    # ==================================================
    # TAB 2 — RESEARCH GAPS
    # ==================================================

    with tab2:
        st.subheader("🚨 Research Gaps & Limitations")
        st.write("Identify limitations and potential research directions.")

        if "analysis" in st.session_state:
            ans = st.session_state["analysis"]
            st.markdown("### ✦ Limitations")
            for lim in ans.get("limitations", []):
                st.markdown(f"- {lim}")
        else:
            st.info("Extract data in the 'Paper Analysis' tab first.")


    # ==================================================
    # TAB 3 — RESEARCH EVOLUTION
    # ==================================================

    with tab3:
        st.subheader("📚 Research Evolution")
        st.write("Find related research using Semantic Scholar + Hybrid Search (BM25 + SPECTER2).")

        search_query = st.text_input("Search related research:", placeholder="e.g. Video Anomaly Detection", key="research_search")

        if st.button("✦ FIND RELATED PAPERS", key="literature_search", use_container_width=True):
            if not search_query.strip():
                st.warning("Enter a research topic.")
            else:
                with st.spinner("Searching Semantic Scholar..."):
                    results = search_papers(search_query, limit=8, use_hybrid=True)

                if isinstance(results, dict) and "error" in results:
                    st.error("Literature search failed: " + results["error"])
                elif not results:
                    st.warning("No related papers found.")
                else:
                    st.success(f"Found {len(results)} related papers.")

                    for paper in results:
                        st.markdown(f"### 📄 {paper['title']}")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.write(f"📅 Year: {paper['year']}")
                        with col2:
                            st.write(f"📈 Citations: {paper['citations']}")
                        with col3:
                            st.write(f"📄 Type: {paper['type']}")

                        if paper["doi"]:
                            st.markdown(f"[🔗 Open DOI]({paper['doi']})")

                        with st.expander("Abstract"):
                            st.write(paper["abstract"])
                        
                        st.divider()


    # ==================================================
    # TAB 4 — ASK THE PAPER
    # ==================================================

    with tab4:
        st.subheader("💬 Ask the Paper")
        st.write("Ask questions about the uploaded research paper and get an AI-generated answer.")

        question = st.text_input("Ask something about the paper:", placeholder="What problem does this paper solve?", key="paper_question")

        if st.button("✦ ASK PAPER", key="ask", use_container_width=True):
            if not question.strip():
                st.warning("Please enter a question.")
            else:
                with st.spinner("Finding the answer..."):
                    answer = answer_question(paper_text, question)
                st.markdown("### ✦ Paper's Answer")
                st.markdown(answer)


    # ==================================================
    # TAB 5 — RAW PAPER
    # ==================================================

    with tab5:
        st.subheader("📄 Extracted Paper Text")
        st.write("Page-wise extracted text from the PDF.")

        for page in pages:
            with st.expander(f"PAGE {page['page']}"):
                st.text(page["text"])


# ==================================================
# LANDING SCREEN
# ==================================================

else:
    st.info("👆 Upload a research paper to begin.")

    st.subheader("✦ What PaperForge Does")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            ### 🔍 Paper Understanding

            Analyze the research problem,
            motivation, methodology, datasets,
            experiments and results.
            """
        )

        st.markdown(
            """
            ### 📊 Static Analysis

            Extract pages, words, sections,
            references, citations, figures,
            tables and equations.
            """
        )

        st.markdown(
            """
            ### 🚨 Research Gap Detection

            Identify limitations, unexplored areas
            and potential research opportunities.
            """
        )

    with col2:
        st.markdown(
            """
            ### 📚 Research Evolution

            Search related scholarly papers and
            explore the surrounding research landscape.
            """
        )

        st.markdown(
            """
            ### 💬 Research Q&A

            Ask questions directly about your
            uploaded research paper.
            """
        )

        st.markdown(
            """
            ### 💡 Research Direction

            Turn research gaps into possible
            future research directions.
            """
        )