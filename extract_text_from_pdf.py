import os
from pdfminer.high_level import extract_text

# pasta de entrada e saída
input_dir = "data/docs/pdf"
output_dir = "data/docs/txt"

# cria a pasta de saída se não existir
os.makedirs(output_dir, exist_ok=True)

# percorre todos os arquivos da pasta
for file in os.listdir(input_dir):
    if file.lower().endswith(".pdf"):
        pdf_path = os.path.join(input_dir, file)
        txt_filename = os.path.splitext(file)[0] + ".txt"
        txt_path = os.path.join(output_dir, txt_filename)

        try:
            text = extract_text(pdf_path)
            with open(txt_path, "w", encoding="utf-8") as f:
                f.write(text)
            print(f"[OK] {file} -> {txt_filename}")
        except Exception as e:
            print(f"[ERRO] {file}: {e}")
