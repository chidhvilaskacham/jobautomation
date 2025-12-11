import os
import sys
from docx import Document

def view_resume(filename=None):
    folder = "generated_resumes"
    
    if not os.path.exists(folder):
        print("❌ No resume folder found.")
        return

    files = [f for f in os.listdir(folder) if f.endswith(".docx")]
    
    if not files:
        print("❌ No resumes found in generated_resumes/.")
        return

    if not filename:
        # Default to latest
        files.sort(key=lambda x: os.path.getmtime(os.path.join(folder, x)), reverse=True)
        filename = files[0]
        print(f"📄 Viewing latest resume: {filename}\n")
    
    path = os.path.join(folder, filename)
    
    try:
        doc = Document(path)
        print("-" * 40)
        for para in doc.paragraphs:
            if para.text.strip():
                print(para.text)
        print("-" * 40)
    except Exception as e:
        print(f"❌ Error reading file: {e}")

if __name__ == "__main__":
    import sys
    fname = sys.argv[1] if len(sys.argv) > 1 else None
    view_resume(fname)
