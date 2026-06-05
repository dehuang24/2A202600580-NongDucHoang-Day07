import os
import fitz 

input_dir = "data/raw_pdfs"
output_dir = "data"

os.makedirs(output_dir, exist_ok=True)

for filename in os.listdir(input_dir):
    if filename.endswith(".pdf"):
        pdf_path = os.path.join(input_dir, filename)
        
        try:
            doc = fitz.open(pdf_path)
            
            md_text = f"# {filename.replace('.pdf', '')}\n\n"
            
            for page in doc:
                md_text += page.get_text("text") + "\n\n"
                
            out_filename = filename.replace(".pdf", ".md")
            out_path = os.path.join(output_dir, out_filename)
            
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(md_text)
                
            print(f"Đã chuyển đổi thành công (an toàn): {out_filename}")
            
        except Exception as e:
            print(f"Lỗi khi xử lý {filename}: {e}")