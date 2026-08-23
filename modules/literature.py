import requests


OPENALEX_URL = "https://api.openalex.org/works"


def search_papers(query, limit=8):

    params = {
        "search": query,
        "per-page": limit,
        "sort": "relevance_score:desc"
    }

    try:
        response = requests.get(
            OPENALEX_URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        papers = []

        for item in data.get("results", []):

            papers.append({
                "title": item.get(
                    "display_name",
                    "Unknown title"
                ),

                "year": item.get(
                    "publication_year",
                    "N/A"
                ),

                "citations": item.get(
                    "cited_by_count",
                    0
                ),

                "doi": item.get(
                    "doi"
                ),

                "type": item.get(
                    "type",
                    "Unknown"
                )
            })

        return papers

    except Exception as e:

        return {
            "error": str(e)
        }


def search_gap_papers(gap, limit=8):

    query = (
        f"{gap} research "
        f"methodology improvement"
    )

    return search_papers(
        query,
        limit=limit
    )