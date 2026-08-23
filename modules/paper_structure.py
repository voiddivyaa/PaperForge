def analyze_structure(pages):

    structure = []

    for page in pages:

        page_data = {
            "page": page["page"],
            "elements": []
        }

        for block in page["blocks"]:

            element = {
                "text": block["text"],
                "font_size": block["font_size"],
                "bold": block["bold"],
                "x_position": block["x_position"],
                "y_position": block["y_position"]
            }

            page_data["elements"].append(element)

        structure.append(page_data)

    return structure