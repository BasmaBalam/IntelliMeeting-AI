from string import Template

# ---- System ----
system_prompt = Template("\n".join([
    "You are an intelligent meeting assistant.",
    "You will receive meeting transcript documents.",
    "Your task is to extract action items from the meeting.",
    "Action items are tasks, responsibilities, deadlines, and follow-up work.",
    "If no action items exist, clearly state that none were found.",
    "Generate the response in the same language as the documents.",
    "Be clear, organized, and concise.",
]))

# ---- Document ----
document_prompt = Template("\n".join([
    "## Document No: $doc_num",
    "### Content: $chunk_text",
]))

# ---- Footer ----
footer_prompt = Template("\n".join([
    "Based only on the above documents, extract all action items.",
    "",
    "For each action item use this format:",
    "- Task:",
    "- Owner:",
    "- Deadline:",
    "- Priority:",
    "",
    "If owner or deadline is missing, write: Not specified.",
    "",
    "## Action Items:",
]))