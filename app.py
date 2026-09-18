

import os
from dotenv import load_dotenv
load_dotenv()
import streamlit as st

from modules.pdf_parser import (
    extract_pdf,
    get_full_text,
    get_chunks,
    get_pdf_thumbnail
)

from modules.static_metrices import (
    calculate_metrics
)

from modules.analyzer import (
    analyze_paper,
    answer_question,
    validate_novelty
)

from modules.literature import (
    search_papers,
    get_embedding
)

from modules.database import init_db, save_paper, save_chunks, query_similar_chunks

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

if "session_paper_ids" not in st.session_state:
    st.session_state.session_paper_ids = []

if "paper_states" not in st.session_state:
    st.session_state.paper_states = {}

if "active_file_name" not in st.session_state:
    st.session_state.active_file_name = None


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
    <p style="text-align:center; color:#aaa8c0; font-size:17px; margin-top:-10px;">
    AI-Powered Research Intelligence Platform &nbsp;·&nbsp; 
    <b>Understand → Analyze → Discover → Research</b>
    </p>
    """,
    unsafe_allow_html=True
)


# ==================================================
# SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown(
        """
        ## 📚 PaperForge
        
        **AI-Powered Research Intelligence Platform**
        
        Upload research papers and PaperForge will
        extract structured insights, detect research gaps,
        find related literature, validate the novelty of your ideas,
        and answer your questions — all powered by
        local or cloud AI.
        """
    )

    st.divider()

    st.markdown(
        "<p style='text-align:center; color:#555; font-size:12px;'>© 2026 Team PaperForge</p>",
        unsafe_allow_html=True
    )


# ==================================================
# FEATURE CARDS
# ==================================================

st.subheader("✦ What PaperForge Does")

fc1, fc2, fc3 = st.columns(3)

with fc1:
    st.markdown(
        """
        #### 🔍 Paper Understanding
        Analyze the research problem, motivation,
        methodology, datasets, experiments and results.
        """
    )

with fc2:
    st.markdown(
        """
        #### 📊 Static Analysis
        Extract pages, words, sections, references,
        citations, figures, tables and equations.
        """
    )

with fc3:
    st.markdown(
        """
        #### 🚨 Gap Detection
        Identify limitations, unexplored areas
        and potential research opportunities.
        """
    )

fc4, fc5, fc6 = st.columns(3)

with fc4:
    st.markdown(
        """
        #### 📚 Research Evolution
        Search related scholarly papers and explore
        the surrounding research landscape.
        """
    )

with fc5:
    st.markdown(
        """
        #### 💬 Research Q&A
        Ask questions directly about your uploaded
        research paper and get instant answers.
        """
    )

with fc6:
    st.markdown(
        """
        #### 💡 Novelty Checker
        Validate whether your proposed methodology
        already exists in the uploaded literature.
        """
    )

st.divider()


# ==================================================
# UPLOAD
# ==================================================

st.subheader("✦ Begin Your Research Journey")

st.write(
    "Upload one or more research papers to get started."
)

uploaded_files = st.file_uploader(
    "📄 Upload Research Paper(s)",
    type=["pdf"],
    accept_multiple_files=True
)


# ==================================================
# PAPER LOADED
# ==================================================

if uploaded_files:

    # --------------------------------------------------
    # VISUAL ACTIVE PAPER SELECTION
    # --------------------------------------------------
    st.write("---")
    st.subheader("✦ Your Uploaded Papers")
    
    cols = st.columns(len(uploaded_files))
    
    # Ensure current files are in state
    for idx, file in enumerate(uploaded_files):
        fname = file.name
        
        if fname not in st.session_state.paper_states:
            with st.spinner(f"Loading {fname}..."):
                file.seek(0)
                thumb = get_pdf_thumbnail(file.getvalue())
                
                file.seek(0)
                pages = extract_pdf(file)
                paper_text = get_full_text(pages)
                metrics = calculate_metrics(pages)
                chunks = get_chunks(paper_text)
                
                st.session_state.paper_states[fname] = {
                    "thumbnail": thumb,
                    "pages": pages,
                    "paper_text": paper_text,
                    "metrics": metrics,
                    "chunks": chunks,
                    "analysis": None,
                    "paper_id": None
                }
        
        state = st.session_state.paper_states[fname]
        is_active = (st.session_state.active_file_name == fname)
        is_processed = state["analysis"] is not None
        
        with cols[idx]:
            if state["thumbnail"]:
                st.image(state["thumbnail"], use_container_width=True)
            status = "✅ Processed" if is_processed else "⏳ Waiting"
            st.markdown(f"**{fname}**\n\n{status}")
            
            btn_label = "📍 Active" if is_active else "Select"
            if st.button(btn_label, key=f"sel_{fname}", disabled=is_active):
                st.session_state.active_file_name = fname
                st.rerun()

    # Default active file
    valid_names = [f.name for f in uploaded_files]
    if not st.session_state.active_file_name or st.session_state.active_file_name not in valid_names:
        st.session_state.active_file_name = valid_names[0]

    active_file_name = st.session_state.active_file_name
    active_state = st.session_state.paper_states[active_file_name]

    # Data for current active paper
    pages = active_state["pages"]
    paper_text = active_state["paper_text"]
    metrics = active_state["metrics"]
    chunks = active_state["chunks"]

    # --------------------------------------------------
    # SUCCESS
    # --------------------------------------------------

    st.success(f"Active Paper: {active_file_name}")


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

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
        [
            "🔍 Paper Analysis",
            "🚨 Research Gaps",
            "📚 Research Evolution",
            "💬 Ask the Paper",
            "📄 Raw Paper",
            "💡 Novelty Checker"
        ]
    )


    # ==================================================
    # TAB 1 — PAPER ANALYSIS
    # ==================================================

    with tab1:
        st.subheader("🔍 Intelligent Paper Analysis")
        st.write("Understand the problem, methodology, and results of the paper (Extracted via Qwen).")

        already_processed = active_state["analysis"] is not None

        if already_processed:
            st.info("✅ This paper has already been processed. Switch to another paper or view the results below.")

        if st.button("✦ EXTRACT STRUCTURED DATA", key="analyze", use_container_width=True, disabled=already_processed):
            with st.spinner("🧠 Analyzing paper and extracting structured data..."):
                analysis = analyze_paper(paper_text)
                
                if "error" in analysis:
                    st.error(analysis["error"])
                else:
                    st.session_state.paper_states[active_file_name]["analysis"] = analysis
                    st.success("Extraction complete!")
                    
                    with st.spinner("💾 Saving paper to vector memory for Novelty Checker..."):
                        paper_id = save_paper(active_file_name, analysis)
                        if paper_id:
                            st.session_state.paper_states[active_file_name]["paper_id"] = paper_id
                            if paper_id not in st.session_state.session_paper_ids:
                                st.session_state.session_paper_ids.append(paper_id)
                            # Generate embeddings
                            embeddings = [get_embedding(c) for c in chunks]
                            save_chunks(paper_id, chunks, embeddings)
                            st.toast("Saved to PostgreSQL Vector DB!")
                            st.rerun()

        if active_state["analysis"] is not None:
            ans = active_state["analysis"]
            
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

        if active_state["analysis"] is not None:
            ans = active_state["analysis"]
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
    # TAB 6 — NOVELTY CHECKER
    # ==================================================

    with tab6:
        st.subheader("💡 Novelty Checker & Idea Validation")
        st.write("Check if your proposed methodology already exists in the uploaded papers.")
        
        # We need all papers processed to check novelty
        st.markdown("**Select baseline papers to check novelty against:**")
        selected_paper_ids = []
        for fname, state in st.session_state.paper_states.items():
            if state["paper_id"] is not None:
                if st.checkbox(f"✅ {fname}", value=True, key=f"check_{fname}"):
                    selected_paper_ids.append(state["paper_id"])
                    
        if not selected_paper_ids:
            st.info("No processed papers selected. Please select a paper or analyze one in Tab 1.")
            
        research_idea = st.text_area("Propose your methodology or research idea here:", height=150, placeholder="e.g. We propose a hybrid CNN-RNN architecture for real-time video anomaly detection...")

        if st.button("✦ CHECK NOVELTY", key="check_novelty", use_container_width=True):
            if not research_idea.strip():
                st.warning("Please enter your research idea.")
            elif not selected_paper_ids:
                st.warning("No baseline papers selected.")
            else:
                with st.spinner("Finding relevant excerpts across selected baseline papers..."):
                    idea_embedding = get_embedding(research_idea)
                    retrieved_chunks = query_similar_chunks(
                        idea_embedding, 
                        limit=5, 
                        paper_ids=selected_paper_ids
                    )
                
                if not retrieved_chunks:
                    st.warning("No papers in the database to compare against. Please analyze them in Tab 1 first.")
                else:
                    with st.spinner("Analyzing novelty against retrieved literature..."):
                        novelty_analysis = validate_novelty(research_idea, retrieved_chunks)
                    
                    st.markdown("### ✦ Novelty Analysis")
                    st.markdown(novelty_analysis)
                    
                    with st.expander("See Retrieved Excerpts"):
                        for i, chunk in enumerate(retrieved_chunks, 1):
                            st.markdown(f"**Excerpt {i}:**")
                            st.info(chunk.replace('#', ''))


