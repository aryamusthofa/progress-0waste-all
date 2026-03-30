import os
import sys
import time
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

from ai_client import AIClient
from ai_generator import OutlineGenerator, ContentExpander
from book_builder import BookBuilder

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_banner():
    clear_screen()
    print(Fore.CYAN + "="*60)
    print(Fore.CYAN + " "*12 + "AI AUTO WORD BOOK GENERATOR")
    print(Fore.CYAN + "="*60)
    print(Style.DIM + "Target: 60+ Pages | Format: .docx")
    print()

def get_user_input():
    title = input(Fore.YELLOW + "Enter the Book Title: " + Style.RESET_ALL).strip()
    if not title:
        print(Fore.RED + "Title cannot be empty.")
        sys.exit(1)
        
    print("\nDo you want to add Custom Details/Concepts?")
    print("1. No (Auto-generate a default 12-chapter book)")
    print("2. Yes (Custom Instructions)")
    
    while True:
        choice = input(Fore.YELLOW + "> " + Style.RESET_ALL).strip()
        if choice in ['1', '2']:
             break
        print(Fore.RED + "Invalid choice. Enter 1 or 2.")
        
    if choice == '1':
        return title, "no", ""
    
    print("\nCustom Instruction Options:")
    print("A. Instruct List by AI (You give theme/style, AI creates the outline)")
    print("B. Your Instruct (Direct unstructured writing - Skip outline)")
    
    while True:
        custom_type = input(Fore.YELLOW + "> " + Style.RESET_ALL).strip().upper()
        if custom_type in ['A', 'B']:
            break
        print(Fore.RED + "Invalid choice. Enter A or B.")
        
    print("\n" + Fore.GREEN + "Enter your detailed custom instructions:")
    print(Style.DIM + "(e.g., 'Make it 15 chapters, humor style, focus on startups')")
    instructions = input(Fore.YELLOW + "> " + Style.RESET_ALL).strip()
    
    return title, custom_type, instructions

def run_direct_instruct(ai, builder: BookBuilder, title: str, instructions: str):
    print(Fore.MAGENTA + "\n[DIRECT INSTRUCT MODE]")
    print(Fore.CYAN + "Generating entire book content continuously. This might take a while...")
    
    prompt = f"""
Write an extremely long, comprehensive, and detailed book.
Title: {title}
User Strict Instructions: {instructions}

Write the ENTIRE book. Do not just write an outline. Write as much extensive text as possible.
Use `# ` for Chapters and `## ` for Subchapters so I can parse them.
Write thousands of words. Dive deep.
"""
    # For a full book in one go, a single LLM call is almost guaranteed to hit output token limits (e.g. 4096 tokens).
    # This mode from the prompt is conceptually flawed for a 60-page book in one API call, 
    # but we implement a chunking workaround or just let it try its best.
    
    response = ai.generate_text(
        prompt=prompt,
        system_prompt="You are an expert ghostwriter. Output markdown with # Chapter and ## Subchapter headings.",
        max_retries=3,
        delay_seconds=10
    )
    
    print(Fore.GREEN + "Generation Complete! Parsing into Word document...\n")
    
    # Simple markdown parser for Direct Instruct
    lines = response.split('\n')
    current_text = []
    
    for line in lines:
        if line.startswith('# '):
            if current_text:
                builder.add_content('\n'.join(current_text))
                current_text = []
            builder.add_page_break()
            builder.add_chapter_title(line[2:].strip())
        elif line.startswith('## '):
            if current_text:
                builder.add_content('\n'.join(current_text))
                current_text = []
            builder.add_subchapter_title(line[3:].strip())
        else:
            current_text.append(line)
            
    if current_text:
        builder.add_content('\n'.join(current_text))

def main():
    print_banner()
    
    try:
        # Load API client (Prioritize Gemini for large contexts/generous free tiers, fallback to Groq)
        try:
             ai = AIClient(provider="gemini")
             print(Fore.GREEN + "Connected to Google Gemini API.")
        except Exception as e:
             print(Fore.YELLOW + f"Gemini connection failed ({e}). Falling back to Groq...")
             ai = AIClient(provider="groq")
             print(Fore.GREEN + "Connected to Groq API.")
    except Exception as e:
        print(Fore.RED + f"CRITICAL: Failed to initialize any AI Provider. Check your API Keys in .env\nError: {e}")
        sys.exit(1)
        
    title, mode, instructions = get_user_input()
    
    builder = BookBuilder(title)
    outline_gen = OutlineGenerator(ai)
    expander = ContentExpander(ai)
    
    print("\n" + Fore.CYAN + "="*60)
    print(Fore.CYAN + f"Starting Book Generation: '{title}'")
    print(Fore.CYAN + "="*60 + "\n")
    
    start_time = time.time()
    
    if mode == "B":
        run_direct_instruct(ai, builder, title, instructions)
    else:
        # 1. GENERATE OUTLINE
        print(Fore.YELLOW + "Step 1: Generating Book Outline...")
        try:
             if mode == "no":
                 outline_data = outline_gen.generate_default_outline(title)
             elif mode == "A":
                 outline_data = outline_gen.generate_custom_outline(title, instructions)
                 
             chapters = outline_data.get("chapters", [])
             total_chapters = len(chapters)
             print(Fore.GREEN + f"Outline generated successfully! ({total_chapters} chapters)")
        except Exception as e:
             print(Fore.RED + f"Failed to generate outline: {e}")
             sys.exit(1)
             
        # 2. GENERATE CONTENT LOOP
        print(Fore.YELLOW + "\nStep 2: Expanding Content (This will take a significant amount of time)...")
        
        for chapter in chapters:
             chapter_title = f"Chapter {chapter.get('chapter_number')}: {chapter.get('chapter_title')}"
             print(Fore.MAGENTA + f"\nWriting {chapter_title}...")
             builder.add_chapter_title(chapter_title)
             
             subchapters = chapter.get("subchapters", [])
             for sub in subchapters:
                 sub_title = f"{sub.get('subchapter_number')} {sub.get('subchapter_title')}"
                 print(Fore.CYAN + f"  -> Generating: {sub_title}")
                 
                 builder.add_subchapter_title(sub_title)
                 
                 content = expander.generate_subchapter_content(
                     book_title=title,
                     chapter_title=chapter_title,
                     subchapter_title=sub_title,
                     description=sub.get("description", ""),
                     global_instructions=instructions if mode == "A" else ""
                 )
                 
                 builder.add_content(content)
             
             builder.add_page_break()
             
    # 3. SAVE FILE
    print(Fore.YELLOW + "\nStep 3: Compiling Word Document...")
    output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "output")
    safe_title = "".join([c for c in title if c.isalpha() or c.isdigit() or c==' ']).rstrip()
    filepath = os.path.join(output_dir, f"{safe_title}.docx")
    
    builder.save(filepath)
    
    end_time = time.time()
    duration = (end_time - start_time) / 60
    
    print(Fore.GREEN + f"\nSUCCESS! Book generation completed in {duration:.2f} minutes.")
    print(Fore.GREEN + f"File saved at: {filepath}")

if __name__ == "__main__":
    main()
