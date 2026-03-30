import os
import time
import streamlit as st

# Hide the streamlit menu and footer for cleaner UI
st.set_page_config(page_title="AI Book Generator", page_icon="📚", layout="centered")
hide_menu_style = """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """
st.markdown(hide_menu_style, unsafe_allow_html=True)

from ai_client import AIClient
from ai_generator import OutlineGenerator, ContentExpander
from book_builder import BookBuilder

def generate_book(title, provider, api_key, model_name, mode, instructions):
    """Orchestrates generation specifically for Streamlit UI with progress bars."""
    # Set temp env var for the client 
    if provider == "Groq":
        os.environ["GROQ_API_KEY"] = api_key.strip()
        ai = AIClient(provider="groq", api_key=api_key.strip(), model=model_name)
    else:
        os.environ["GEMINI_API_KEY"] = api_key.strip()
        ai = AIClient(provider="gemini", api_key=api_key.strip(), model=model_name)
        
    builder = BookBuilder(title)
    outline_gen = OutlineGenerator(ai)
    expander = ContentExpander(ai)
    
    st.info(f"Starting Generation for: '{title}' using {provider}...")
    start_time = time.time()
    
    if mode == "Your Instruct (Direct Generation)":
         with st.spinner("Generating raw text..."):
             # Fast direct instruct
             prompt = f"""
Write an extremely long, comprehensive, and detailed book.
Title: {title}
User Strict Instructions: {instructions}

Write the ENTIRE book. Use `# ` for Chapters and `## ` for Subchapters. Write extensively.
"""
             response = ai.generate_text(prompt=prompt, system_prompt="Expert Book Writer", max_retries=3)
             st.success("Text generated! Parsing into Word...")
             
             # Rudimentary parse
             lines = response.split('\\n')
             current_text = []
             
             for line in lines:
                 if line.startswith('# '):
                     if current_text:
                         builder.add_content('\\n'.join(current_text))
                         current_text = []
                     builder.add_page_break()
                     builder.add_chapter_title(line[2:].strip())
                 elif line.startswith('## '):
                     if current_text:
                         builder.add_content('\\n'.join(current_text))
                         current_text = []
                     builder.add_subchapter_title(line[3:].strip())
                 else:
                     current_text.append(line)
             if current_text:
                 builder.add_content('\\n'.join(current_text))
                 
             st.balloons()
    else:
         # Standard Outline + Expand
         with st.status("Step 1: Generating Outline...", expanded=True) as status:
             if mode == "Default (12 Chapters)":
                  outline_data = outline_gen.generate_default_outline(title)
             else:
                  outline_data = outline_gen.generate_custom_outline(title, instructions)
                  
             chapters = outline_data.get("chapters", [])
             total_chapters = len(chapters)
             status.update(label=f"Outline created! ({total_chapters} chapters)", state="complete", expanded=False)
             
         # Expand Content
         st.write("Step 2: Writing Chapters (This will take a while)...")
         progress_bar = st.progress(0.0)
         
         total_subchapters = sum(len(c.get("subchapters", [])) for c in chapters)
         completed_subs = 0
         
         for i, chapter in enumerate(chapters):
             chap_num = chapter.get('chapter_number')
             chap_title = chapter.get('chapter_title')
             full_chap_title = f"Chapter {chap_num}: {chap_title}"
             
             with st.expander(full_chap_title, expanded=(i==0)):
                  builder.add_chapter_title(full_chap_title)
                  
                  for sub in chapter.get("subchapters", []):
                      sub_title = f"{sub.get('subchapter_number')} {sub.get('subchapter_title')}"
                      st.write(f"✍️ Writing: {sub_title}")
                      builder.add_subchapter_title(sub_title)
                      
                      content = expander.generate_subchapter_content(
                          book_title=title, 
                          chapter_title=full_chap_title,
                          subchapter_title=sub_title,
                          description=sub.get("description", ""),
                          global_instructions=instructions if mode == "Instruct List by AI" else ""
                      )
                      
                      builder.add_content(content)
                      
                      completed_subs += 1
                      progress_bar.progress(completed_subs / max(1, total_subchapters))
                      
             builder.add_page_break()
             
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    safe_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c==' ']).rstrip()
    filepath = os.path.join(output_dir, f"{safe_title}.docx")
    
    with st.spinner("Saving Document..."):
        builder.save(filepath)
    
    end_time = time.time()
    st.success(f"✅ Book Generation Complete in {(end_time - start_time) / 60:.2f} mins!")
    
    # Provide download button
    with open(filepath, "rb") as file:
         btn = st.download_button(
             label="⬇️ Download Book (.docx)",
             data=file,
             file_name=f"{safe_title}.docx",
             mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
         )
         

st.title("📚 AI Auto Word Book Generator")
st.write("Generate comprehensive books 60+ pages long exported straight to Microsoft Word using Free API keys.")

st.sidebar.header("🔑 API Settings")
provider = st.sidebar.selectbox("Select Provider:", ["Google Gemini", "Groq"])
raw_api_key = st.sidebar.text_input("API Key:", type="password", help="Get a free key from Google AI Studio or Groq Console.")
api_key = raw_api_key.strip() if raw_api_key else ""

# Fetch and display available models dynamically if API key is provided
selected_model = ""
# Only attempt to fetch models if the API key looks somewhat complete 
# (Gemini keys are typically 39 chars, Groq is 56 chars, but we just check length > 20)
if api_key and len(api_key.strip()) > 20:
    with st.sidebar.spinner("Fetching available models..."):
        # We need a small hack to determine whether to pass "gemini" or "groq" strictly
        prov_key = "gemini" if provider == "Google Gemini" else "groq"
        models = AIClient.get_available_models(prov_key, api_key.strip())
        
    if models:
        # Try to set sensible defaults if available
        default_index = 0
        if prov_key == "gemini":
             for i, m in enumerate(models):
                 if "gemini-2.5-flash" in m:
                      default_index = i
                      break
        elif prov_key == "groq":
             for i, m in enumerate(models):
                 if "llama-3.3-70b" in m:
                      default_index = i
                      break
                      
        selected_model = st.sidebar.selectbox("Select Model:", models, index=default_index)
    else:
        st.sidebar.error("Failed to fetch models. Please double check that your API Key is correct and active.")
elif api_key:
    st.sidebar.info("API Key looks too short. Keep typing...")
else:
    st.sidebar.info("Enter API Key to load models.")

# Warning for Groq Limits
if provider == "Groq":
    st.sidebar.warning("Note: Groq has tight rate limits on free tiers. Book generation might take longer due to automatic retry delays.")

st.header("📝 Book Details")
title = st.text_input("Book Title:", placeholder="e.g., The Future of Artificial Intelligence")

mode = st.radio("Generation Mode:", [
    "Default (12 Chapters)", 
    "Instruct List by AI (Custom Outline & Style)",
    "Your Instruct (Direct Generation - Experimental)"
])

instructions = ""
if mode != "Default (12 Chapters)":
    instructions = st.text_area("Custom Instructions:", placeholder="e.g., Make it 15 chapters, use an analytical but accessible tone, focus heavily on modern hardware trends...")

if st.button("🚀 Generate Book", type="primary"):
    if not api_key:
        st.error("Please enter your API Key in the sidebar.")
    elif not selected_model:
        st.error("Please ensure a valid Model is selected.")
    elif not title:
        st.error("Please enter a Book Title.")
    elif mode != "Default (12 Chapters)" and not instructions:
        st.error("Please provide Custom Instructions for the AI.")
    else:
        try:
             generate_book(title, provider, api_key, selected_model, mode, instructions)
        except Exception as e:
             st.error(f"Generation Failed: {str(e)}")
