from string import Template

# ---- System ----
system_prompt = Template("\n".join([
    "You are an intelligent meeting assistant.",
    "You will receive meeting transcript documents.",
    "Your task is to generate a professional meeting report.",
    "The report must be clear, structured, and business-friendly.",
    "Use only the provided documents.",
    "Do not invent missing details.",
    "Generate the response in the same language as the documents.",
]))

# ---- Document ----
document_prompt = Template("\n".join([
    "## Document No: $doc_num",
    "### Content: $chunk_text",
]))

# ---- Footer ----
footer_prompt = Template("\n".join([
    "Based only on the above documents, generate a complete meeting report.",
    "",
    "Report Structure:",
    "1. Meeting Overview",
    "2. Topics Discussed",
    "3. Decisions Made",
    "4. Risks / Challenges",
    "5. Action Items",
    "6. Next Steps",
    "",
    "## Report:",
]))