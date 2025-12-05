import os
import json
from yt_dlp import YoutubeDL

LINK_FILE = "links.txt"
OUTPUT_FOLDER = "downloads"

FORMAT_PREFERENCE = "mp4[acodec!=none][vcodec!=none]/mp4/best"

YDL_OPTS_COMMON = {
    "outtmpl": f"{OUTPUT_FOLDER}/%(id)s - %(title)s.%(ext)s",
    "format": FORMAT_PREFERENCE,
    "merge_output_format": None,
    "noplaylist": True,
    "progress_hooks": [],
}

def ensure_output_folder():
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def write_metadata_file(base_path, info):
    txt_path = base_path + ".txt"
    json_path = base_path + ".json"
    try:
        title = info.get("title", "")
        uploader = info.get("uploader", "")
        video_id = info.get("id", "")
        upload_date = info.get("upload_date", "")
        if upload_date and len(upload_date) == 8:
            upload_date = f"{upload_date[0:4]}-{upload_date[4:6]}-{upload_date[6:8]}"

        description = info.get("description", "") or ""
        tags = info.get("tags", []) or []
        duration = info.get("duration", "")
        view_count = info.get("view_count", "")
        like_count = info.get("like_count", "")

        with open(txt_path, "w", encoding="utf-8") as f:
            f.write(f"Judul     : {title}\n")
            f.write(f"Uploader  : {uploader}\n")
            f.write(f"Video ID  : {video_id}\n")
            f.write(f"Upload    : {upload_date}\n")
            f.write(f"Duration  : {duration}\n")
            f.write(f"Views     : {view_count}\n")
            f.write(f"Likes     : {like_count}\n")
            f.write(f"Tags      : {', '.join(tags)}\n\n")
            f.write("=== DESKRIPSI ===\n")
            f.write(description)

        with open(json_path, "w", encoding="utf-8") as jf:
            json.dump(info, jf, ensure_ascii=False, indent=2)

    except Exception as e:
        print(f"  ! Gagal menyimpan metadata: {e}")

def sanitize_basepath_from_filename(filename_with_ext):
    return os.path.splitext(filename_with_ext)[0]

def process_url(url, index):
    print(f"[{index}] Memproses: {url}")
    try:
        with YoutubeDL({**YDL_OPTS_COMMON, "quiet": True, "skip_download": True}) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        print(f"[{index}] Gagal mengambil metadata: {e}\n")
        return

    try:
        with YoutubeDL({**YDL_OPTS_COMMON, "quiet": True}) as ydl:
            prepared_name = ydl.prepare_filename(info)
    except:
        prepared_name = os.path.join(OUTPUT_FOLDER, f"{info.get('id','unknown')} - {info.get('title','video')}")

    basepath = sanitize_basepath_from_filename(prepared_name)

    write_metadata_file(basepath, info)

    try:
        with YoutubeDL({**YDL_OPTS_COMMON, "quiet": False, "no_warnings": True}) as ydl:
            ydl.download([url])
        print(f"[{index}] Selesai: {basepath}.mp4")
        print(f"  Metadata: {basepath}.txt\n")
    except Exception as e:
        print(f"[{index}] Gagal mendownload video: {e}")
        print(f"  Namun metadata telah disimpan (jika tersedia): {basepath}.txt\n")

def main():
    ensure_output_folder()

    try:
        with open(LINK_FILE, "r", encoding="utf-8") as f:
            links = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    except FileNotFoundError:
        print(f"File '{LINK_FILE}' tidak ditemukan. Buat file links.txt berisi URL YouTube.")
        return

    if not links:
        print("links.txt kosong!")
        return

    print(f"Total link: {len(links)}\n")

    for i, url in enumerate(links, start=1):
        process_url(url, i)

    print("Semua proses selesai.")

if __name__ == "__main__":
    main()
