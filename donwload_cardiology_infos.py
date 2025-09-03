#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
CardioIA – Downloader simples de PDFs (DEFAULT_SOURCES)

O que faz:
- Baixa todos os PDFs listados em DEFAULT_SOURCES para data/textuais/
- Gera um manifest_downloads.json com o status de cada arquivo

Dependência:
  pip install requests

Uso:
  python download_default_sources.py
  # opções:
  #   --outdir .    (diretório base; padrão ".")
  #   --timeout 90  (timeout por requisição, em segundos)
"""

from __future__ import annotations
import argparse
import json
from pathlib import Path
from typing import Any
import requests, time
from pathlib import Path


import requests

# fontes
DEFAULT_SOURCES = [
    {
        "title": "Diretrizes Brasileiras de Hipertensão Arterial – 2020 (SBC)",
        "url_pdf": "https://departamentos.cardiol.br/sbc-dha/profissional/pdf/Diretriz-HAS-2020.pdf",
        "license_note": "Uso acadêmico com citação à Sociedade Brasileira de Cardiologia.",
        "language": "pt"
    },
    {
        "title": "Linha de Cuidado do Adulto com Hipertensão Arterial Sistêmica – Ministério da Saúde",
        "url_pdf": "https://bvsms.saude.gov.br/bvs/publicacoes/linha_cuidado_adulto_hipertens%C3%A3o_arterial.pdf",
        "license_note": "Documento público do Ministério da Saúde. Cite a fonte.",
        "language": "pt"
    },
    # {
    #     "title": "WHO Fact Sheet: Cardiovascular diseases (CVDs)",
    #     "url_pdf": "https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
    #     "license_note": "Conteúdo aberto da OMS; cite a fonte.",
    #     "lang": "en"
    # }
]

# utilis
def safe_filename(text: str) -> str:
    """Gera um nome de arquivo seguro."""
    return "".join(c if c.isalnum() or c in "._- " else "_" for c in text).strip().replace(" ", "_")[:150]

def download_pdf(url: str, dest: Path, timeout: int, retries: int, insecure: bool) -> str | None:
    """
    Baixa o PDF para 'dest'.
    - retries tentativas
    - se der erro de SSL em https, tenta fallback para http (1 vez)
    - se --insecure, desliga verificação SSL
    Retorna None em sucesso; string com erro em falha.
    """
    sess = requests.Session()
    sess.headers.update({
        "User-Agent": "CardioIA/pdf-downloader (requests; Python)",
        "Accept": "application/pdf,application/octet-stream,*/*",
    })

    verify = not insecure
    tried_http_fallback = False
    last_err = None

    for _ in range(max(1, retries)):
        try_url = url
        try:
            r = sess.get(try_url, timeout=timeout, verify=verify)
            r.raise_for_status()
            dest.write_bytes(r.content)
            return None
        except requests.exceptions.SSLError as e:
            last_err = f"SSL error: {e}"
            # fallback https->http apenas 1 vez
            if (not tried_http_fallback) and try_url.lower().startswith("https://"):
                try_url = "http://" + try_url[len("https://"):]
                tried_http_fallback = True
                try:
                    r = sess.get(try_url, timeout=timeout, verify=False)  # http não usa TLS
                    r.raise_for_status()
                    dest.write_bytes(r.content)
                    return None
                except Exception as e2:
                    last_err = f"{last_err} | http fallback falhou: {e2}"
        except Exception as e:
            last_err = f"{type(e).__name__}: {e}"
        time.sleep(1.2)  # pequeno backoff

    return f"Falha ao baixar {url}: {last_err}"

# pipeline
def run(outdir: str, timeout: int, retries: int, insecure: bool) -> None:
    base = Path(outdir).resolve() / "data" / "textuais"
    base.mkdir(parents=True, exist_ok=True)

    manifest_path = base / "manifest_downloads.json"
    manifest: list[dict[str, Any]] = []

    for src in DEFAULT_SOURCES:
        title = src["title"]
        url = src["url_pdf"]
        language = src.get("language", "pt")
        license_note = src.get("license_note", "")

        pdf_filename = safe_filename(title) + ".pdf"
        pdf_path = base / pdf_filename

        error_msg: str | None = None
        if not pdf_path.exists():
            error_msg = download_pdf(url, pdf_path, timeout=timeout, retries=retries, insecure=insecure)

        manifest.append({
            "title": title,
            "url_pdf": url,
            "language": language,
            "license_note": license_note,
            "pdf_file": str(pdf_path),
            "downloaded": pdf_path.exists(),
            "error": error_msg,
        })

        status = "OK" if pdf_path.exists() else "ERRO"
        print(f"[{status}] {title}")
        if error_msg:
            print(f"  -> {error_msg}")

    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nSaída em:", base)
    print("- manifest_downloads.json atualizado")
    print("- PDFs baixados (quando possível)")


# CLI
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default=".")
    ap.add_argument("--timeout", type=int, default=90)
    ap.add_argument("--retries", type=int, default=3)
    ap.add_argument("--insecure", action="store_true", help="Ignora verificação SSL (use conscientemente)")
    args = ap.parse_args()

    run(outdir=args.outdir, timeout=args.timeout, retries=args.retries, insecure=args.insecure)
   

if __name__ == "__main__":
    main()
