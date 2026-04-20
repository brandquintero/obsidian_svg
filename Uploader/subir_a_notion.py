import os
import requests
from dotenv import load_dotenv
from datetime import datetime
 
load_dotenv()
 
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = "2287c5f864d9807da510f374cf1d3d76"
GITHUB_USER = "brandquintero"
GITHUB_REPO = "obsidian_svg"
GITHUB_BRANCH = "main"
CARPETA = "Podcasts/Esta frase la utilizan todos los mentirosos"
YOUTUBE_LINK = "https://www.youtube.com/watch?v=1WFAYe03smk&t=540s"
 
HEADERS = {
    "Authorization": f"Bearer {NOTION_TOKEN}",
    "Content-Type": "application/json",
    "Notion-Version": "2022-06-28"
}
 
def get_svgs_from_github():
    url = f"https://api.github.com/repos/{GITHUB_USER}/{GITHUB_REPO}/git/trees/{GITHUB_BRANCH}?recursive=1"
    response = requests.get(url)
    response.raise_for_status()
    tree = response.json().get("tree", [])
    svgs = [item["path"] for item in tree if item["path"].endswith(".svg") and item["path"].startswith(CARPETA + "/")]
    return svgs
 
 
def build_raw_url(path):
    return f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/{GITHUB_BRANCH}/{path}"
 
 
def create_notion_page(svg_paths):
    # Título y portada
    if YOUTUBE_LINK:
        if "youtu.be/" in YOUTUBE_LINK:
            video_id = YOUTUBE_LINK.split("youtu.be/")[1].split("?")[0]
        else:
            video_id = YOUTUBE_LINK.split("v=")[1].split("&")[0]
        oembed = requests.get(f"https://www.youtube.com/oembed?url={YOUTUBE_LINK}&format=json").json()
        titulo = oembed.get("title", "Video de YouTube")
        thumbnail_url = f"https://img.youtube.com/vi/{video_id}/maxresdefault.jpg"
    else:
        titulo = f"SVGs — {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        thumbnail_url = None
 
    # Bloques de imagen
    image_blocks = []
    for path in svg_paths:
        url = build_raw_url(path)
        image_blocks.append({
            "object": "block",
            "type": "image",
            "image": {"type": "external", "external": {"url": url}}
        })
 
    properties = {
        "Nombre": {
            "title": [{"text": {"content": titulo}}]
        }
    }
 
    if thumbnail_url:
        properties["Portada"] = {
            "files": [
                {
                    "name": "thumbnail",
                    "type": "external",
                    "external": {"url": thumbnail_url}
                }
            ]
        }
 
    payload = {
        "parent": {"database_id": DATABASE_ID},
        "properties": properties,
        "children": image_blocks
    }
 
    response = requests.post(
        "https://api.notion.com/v1/pages",
        headers=HEADERS,
        json=payload
    )
 
    if response.status_code == 200:
        page = response.json()
        print(f"✅ Página creada: {page['url']}")
        print(f"   {len(svg_paths)} imágenes subidas")
    else:
        print(f"❌ Error {response.status_code}: {response.text}")
 
 
if __name__ == "__main__":
    print("🔍 Buscando SVGs en el repositorio...")
    svgs = get_svgs_from_github()
 
    if not svgs:
        print("No se encontraron SVGs en el repositorio.")
    else:
        print(f"   Encontrados: {len(svgs)} SVGs")
        for s in svgs:
            print(f"   - {s}")
        create_notion_page(svgs)