
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Baixa o CheXlocalize a partir de um link SAS do Azure (container-level).

Uso:
  python download_chexlocalize_azure.py --source "<cole o SAS aqui>" --outdir .
  # opções:
  #   --max_files 0        (0 = sem limite; padrão 0)
  #   --ext .zip .csv      (filtra extensões; por padrão baixa tudo)
  #   --concurrency 4      (número de downloads em paralelo; padrão 4)
  #   --timeout 120        (timeout em segundos por requisição; padrão 120)

Governança:
- Respeite o Acordo de Uso de Pesquisa da Stanford: não redistribua o dataset nem compartilhe o link SAS.

Dependência: 
pip install azure.storage.blob
pip install python-dotenv
pip install tqdm

"""

from __future__ import annotations
import argparse
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urlparse, urlunparse
from typing import List, Tuple, Dict

import pandas as pd
from tqdm import tqdm
from azure.storage.blob import ContainerClient, BlobClient

import os
from dotenv import load_dotenv

# carrega variáveis SOURCE do .env
load_dotenv()

SOURCE = os.getenv("SOURCE")

if not SOURCE:
    raise RuntimeError("Defina SOURCE no arquivo .env ou no ambiente do sistema")

def normalize_blob_endpoint(sas_url: str) -> str:
    """
    Se o SAS vier com domínio dfs.core.windows.net (ADLS Gen2), converte para blob.core.windows.net,
    que funciona com azure-storage-blob.
    """
    parsed = urlparse(sas_url)
    netloc = parsed.netloc
    if "dfs.core.windows.net" in netloc:
        netloc = netloc.replace("dfs.core.windows.net", "blob.core.windows.net")
        parsed = parsed._replace(netloc=netloc)
        return urlunparse(parsed)
    return sas_url


def should_download(name: str, allowed_exts: List[str]) -> bool:
    if not allowed_exts:
        return True
    lower = name.lower()
    return any(lower.endswith(ext.lower()) for ext in allowed_exts)


def ensure_parent(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def download_one(account_url: str, container_name: str, blob_name: str, sas_token: str,
                 dest_root: Path, timeout: int) -> Tuple[str, str]:
    """
    Baixa um blob e salva em dest_root/blob_name. Retorna (blob_name, error_msg) — error_msg = "" se OK.
    """
    try:
        # destino local
        dest_path = dest_root / blob_name
        ensure_parent(dest_path)

        # cliente do blob com SAS
        blob_url = f"{account_url}/{container_name}/{blob_name}?{sas_token}"
        bc = BlobClient.from_blob_url(blob_url)

        with open(dest_path, "wb") as f:
            stream = bc.download_blob(timeout=timeout, max_concurrency=1)
            f.write(stream.readall())

        return (blob_name, "")
    except Exception as e:
        return (blob_name, f"{type(e).__name__}: {e}")


def parse_container_sas(sas_url: str) -> Tuple[str, str, str]:
    """
    Divide o container SAS em (account_url, container_name, sas_token).
    Ex.: https://acc.blob.core.windows.net/container?sv=...&sig=...  -> 
         ("https://acc.blob.core.windows.net", "container", "sv=...&sig=...")
    """
    parsed = urlparse(sas_url)
    # caminho começa com /container[/prefix] — para container SAS, geralmente só /container
    container_name = parsed.path.strip("/").split("/")[0]
    account_url = f"{parsed.scheme}://{parsed.netloc}"
    sas_token = parsed.query
    if not container_name or not sas_token:
        raise ValueError("SAS inválido. Certifique-se de que é um link do container com query (sv=..., sig=...).")
    return account_url, container_name, sas_token


def list_blobs_with_container_sas(sas_url: str) -> Tuple[ContainerClient, List[Dict]]:
    """
    Cria um ContainerClient com o SAS e lista todos os blobs.
    Retorna (client, lista_de_metadados).
    """
    cc = ContainerClient.from_container_url(sas_url)
    items = []
    for b in cc.list_blobs():
        items.append({
            "name": b.name,
            "size": b.size if hasattr(b, "size") else None,
            "content_type": getattr(b, "content_settings", None).content_type if getattr(b, "content_settings", None) else None
        })
    return cc, items


def run(source: str, outdir: str, max_files: int, exts: List[str], concurrency: int, timeout: int) -> None:
    # normaliza endpoint
    source_norm = normalize_blob_endpoint(source)

    # cria diretório de saída
    dest_root = Path(outdir).resolve() / "data" / "visuais" / "chexlocalize"
    dest_root.mkdir(parents=True, exist_ok=True)

    # separa partes do SAS
    account_url, container_name, sas_token = parse_container_sas(source_norm)

    cc, blobs = list_blobs_with_container_sas(source_norm)
    if not blobs:
        print("Nenhum blob listado. Verifique se o SAS não expirou e se há permissão de leitura (sp=rl).")
        return

    # filtra por extensão, se solicitado
    targets = [b for b in blobs if should_download(b["name"], exts)]
    if max_files > 0:
        targets = targets[:max_files]

    print(f"Total a baixar: {len(targets)} arquivo(s).")
    results = []

    # barra de progresso com download concorrente
    with ThreadPoolExecutor(max_workers=max(1, concurrency)) as ex:
        futures = [
            ex.submit(
                download_one,
                account_url, container_name, b["name"], sas_token, dest_root, timeout
            ) for b in targets
        ]
        for fut in tqdm(as_completed(futures), total=len(futures), desc="Baixando"):
            blob_name, err = fut.result()
            results.append({"blob_name": blob_name, "error": err})

    # salva manifesto simples
    df = pd.DataFrame(results)
    df.to_csv(dest_root / "manifest_azure_downloads.csv", index=False, encoding="utf-8")

    # resumo
    ok = (df["error"] == "").sum()
    fail = (df["error"] != "").sum()
    print(f"\nResumo: OK={ok} | Falhas={fail}")
    print("Saída:", dest_root)
    print("- manifest_azure_downloads.csv")


def main():
    ap = argparse.ArgumentParser(description="Downloader de container Azure via SAS (CheXlocalize).")
    ap.add_argument("--source", default="", help="Cole aqui o link SAS do container (ou defina SOURCE no código).")
    ap.add_argument("--outdir", default=".", help="Diretório base para salvar os arquivos (padrão: .)")
    ap.add_argument("--max_files", type=int, default=0, help="Limite de arquivos (0 = sem limite).")
    ap.add_argument("--ext", nargs="*", default=[], help="Filtrar por extensões (ex.: --ext .zip .csv .png). Vazio = tudo.")
    ap.add_argument("--concurrency", type=int, default=4, help="Número de downloads simultâneos.")
    ap.add_argument("--timeout", type=int, default=120, help="Timeout por requisição (s).")
    args = ap.parse_args()

    source = args.source or SOURCE
    if not source:
        print("Erro: forneça --source '<SAS_URL>' ou cole no código em SOURCE.")
        raise SystemExit(1)

    run(
        source=source,
        outdir=args.outdir,
        max_files=args.max_files,
        exts=args.ext,
        concurrency=args.concurrency,
        timeout=args.timeout,
    )


if __name__ == "__main__":
    main()
