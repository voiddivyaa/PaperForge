

import streamlit as st

from modules.pdf_parser import (
    extract_pdf,
    get_full_text
)

from modules.static_metrices import (
    calculate_metrics
)

from modules.analyzer import (
    analyze_paper,
    detect_gaps,
    answer_question
)

from modules.literature import (
    search_papers
)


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

        st.subheader(
            "🔍 Intelligent Paper Analysis"
        )

        st.write(
            """
            Understand the problem, motivation,
            methodology, datasets, experiments,
            results and contributions of the paper.
            """
        )

        if st.button(
            "✦ ANALYZE PAPER",
            key="analyze",
            use_container_width=True
        ):

            with st.spinner(
                "Analyzing research paper..."
            ):

                analysis = analyze_paper(
                    paper_text
                )

            st.markdown(
                "### ✦ Research Insight"
            )

            st.markdown(analysis)


    # ==================================================
    # TAB 2 — RESEARCH GAPS
    # ==================================================

    with tab2:

        st.subheader(
            "🚨 Research Gap Detection"
        )

        st.write(
            """
            Identify limitations, unexplored areas,
            methodological weaknesses and potential
            future research directions.
            """
        )

        if st.button(
            "✦ DETECT RESEARCH GAPS",
            key="gap",
            use_container_width=True
        ):

            with st.spinner(
                "Analyzing research gaps..."
            ):

                gaps = detect_gaps(
                    paper_text
                )

            st.markdown(
                "### ✦ Potential Research Opportunities"
            )

            st.markdown(gaps)


    # ==================================================
    # TAB 3 — RESEARCH EVOLUTION
    # ==================================================

    with tab3:

        st.subheader(
            "📚 Research Evolution"
        )

        st.write(
            """
            Find related research papers and explore
            how research around this topic has evolved.
            """
        )

        search_query = st.text_input(
            "Search related research:",
            placeholder="e.g. Video Anomaly Detection",
            key="research_search"
        )


        if st.button(
            "✦ FIND RELATED PAPERS",
            key="literature_search",
            use_container_width=True
        ):

            if not search_query.strip():

                st.warning(
                    "Enter a research topic."
                )

            else:

                with st.spinner(
                    "Searching scholarly literature..."
                ):

                    results = search_papers(
                        search_query,
                        limit=8
                    )


                # --------------------------------------
                # ERROR
                # --------------------------------------

                if (
                    isinstance(results, dict)
                    and "error" in results
                ):

                    st.error(
                        "Literature search failed: "
                        + results["error"]
                    )


                # --------------------------------------
                # NO RESULTS
                # --------------------------------------

                elif not results:

                    st.warning(
                        "No related papers found."
                    )


                # --------------------------------------
                # RESULTS
                # --------------------------------------

                else:

                    st.success(
                        f"Found {len(results)} related papers."
                    )


                    for paper in results:

                        st.markdown(
                            f"### 📄 {paper['title']}"
                        )

                        col1, col2, col3 = st.columns(3)


                        with col1:

                            st.write(
                                f"📅 Year: "
                                f"{paper['year']}"
                            )


                        with col2:

                            st.write(
                                f"📈 Citations: "
                                f"{paper['citations']}"
                            )


                        with col3:

                            st.write(
                                f"📄 Type: "
                                f"{paper['type']}"
                            )


                        if paper["doi"]:

                            st.markdown(
                                f"[🔗 Open DOI]({paper['doi']})"
                            )


                        st.divider()


    # ==================================================
    # TAB 4 — ASK THE PAPER
    # ==================================================

    with tab4:

        st.subheader(
            "💬 Ask the Paper"
        )

        st.write(
            """
            Ask questions about the uploaded research
            paper and get an AI-generated answer.
            """
        )


        question = st.text_input(
            "Ask something about the paper:",
            placeholder="What problem does this paper solve?",
            key="paper_question"
        )


        if st.button(
            "✦ ASK PAPER",
            key="ask",
            use_container_width=True
        ):

            if not question.strip():

                st.warning(
                    "Please enter a question."
                )

            else:

                with st.spinner(
                    "Finding the answer..."
                ):

                    answer = answer_question(
                        paper_text,
                        question
                    )

                st.markdown(
                    "### ✦ Paper's Answer"
                )

                st.markdown(answer)


    # ==================================================
    # TAB 5 — RAW PAPER
    # ==================================================

    with tab5:

        st.subheader(
            "📄 Extracted Paper Text"
        )

        st.write(
            "Page-wise extracted text from the PDF."
        )


        for page in pages:

            with st.expander(
                f"PAGE {page['page']}"
            ):

                st.text(
                    page["text"]
                )


# ==================================================
# LANDING SCREEN
# ==================================================

else:

    st.info(
        "👆 Upload a research paper to begin."
    )


    st.subheader(
        "✦ What PaperForge Does"
    )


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