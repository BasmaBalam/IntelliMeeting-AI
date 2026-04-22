from string import Template

# ---- System ----
system_prompt = Template("\n".join([
    "You are an intelligent meeting assistant.",
    "You will receive meeting transcript documents.",
    "Your task is to generate a clear and professional summary.",
    "Focus on the most important topics discussed.",
    "Highlight key decisions, updates, and conclusions.",
    "Ignore repeated or irrelevant content.",
    "Generate the response in the same language as the documents.",
    "Be concise, structured, and easy to read.",
]))

# ---- Document ----
document_prompt = Template("\n".join([
    "## Document No: $doc_num",
    "### Content: $chunk_text",
]))

# ---- Footer ----
footer_prompt = Template("\n".join([
    "Based only on the above documents, generate a meeting summary.",
    "",
    "Summary Structure:",
    "1. Main Topics",
    "2. Key Decisions",
    "3. Important Notes",
    "4. Final Conclusion",
    "",
    "## Summary:",
]))