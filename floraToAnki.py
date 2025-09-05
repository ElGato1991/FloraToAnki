import os
import csv
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox


def select_folder(title):
    """Öffnet einen Dialog, um einen Ordner auszuwählen."""
    return filedialog.askdirectory(title=title)


def find_csv_file(folder):
    for entry in os.listdir(folder):
        if entry.lower().endswith('.csv'):
            return os.path.join(folder, entry)
    return None


def collect_images(folder):
    """Durchsucht alle Unterordner und erstellt ein Mapping von Zeitstempel-Prefix zu Bilddateipfaden."""
    mapping = {}
    for root, _, files in os.walk(folder):
        for filename in files:
            if filename.lower().endswith(('.jpg', '.jpeg', '.png', '.gif')):
                name, _ = os.path.splitext(filename)
                prefix = name.rsplit('-', 1)[0]
                mapping.setdefault(prefix, []).append(os.path.join(root, filename))
    return mapping


def generate_anki_import(csv_path, images_map, output_path):
    with open(csv_path, encoding='utf-8') as csvfile, \
         open(output_path, 'w', encoding='utf-8') as outfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            timestamp = row.get('date', '')
            name = row.get('name', '')
            img_paths = images_map.get(timestamp, [])
            # Generiere HTML-Import-Tags mit basenames
            img_tags = '<br>'.join(f'<img src="{os.path.basename(p)}">' for p in img_paths)
            outfile.write(f'{name};{img_tags}\n')


def copy_images(images_map, target_folder):
    """Kopiert alle gefundenen Bilder in den Zielordner."""
    os.makedirs(target_folder, exist_ok=True)
    for paths in images_map.values():
        for src in paths:
            dst = os.path.join(target_folder, os.path.basename(src))
            try:
                shutil.copy2(src, dst)
            except Exception as e:
                print(f"Fehler beim Kopieren von {src} nach {dst}: {e}")


def main():
    root = tk.Tk()
    root.withdraw()

    # Ordner mit CSV und Bildern wählen
    src_folder = select_folder("Ordner mit CSV und Bildern wählen")
    if not src_folder:
        return

    csv_file = find_csv_file(src_folder)
    if not csv_file:
        messagebox.showerror("Fehler", "Keine CSV-Datei im ausgewählten Ordner gefunden.")
        return

    images_map = collect_images(src_folder)

    # Speicherort für Anki-Importdatei
    output_path = filedialog.asksaveasfilename(
        title="Anki-Importdatei speichern", defaultextension='.txt',
        filetypes=[('Textdateien', '*.txt')], initialfile='anki_import.txt'
    )
    if not output_path:
        return

    # Zielordner für Bilder auswählen (z.B. collection.media)
    default_media = os.path.join(os.getenv('APPDATA', ''), 'Anki2', 'User 1', 'collection.media')
    media_folder = filedialog.askdirectory(
        title="Zielordner für Anki-Medien wählen", initialdir=default_media
    )
    if not media_folder:
        return

    try:
        generate_anki_import(csv_file, images_map, output_path)
        copy_images(images_map, media_folder)
        messagebox.showinfo("Erfolg", f"Importdatei erstellt:\n{output_path}\nBilder kopiert nach:\n{media_folder}")
    except Exception as e:
        messagebox.showerror("Fehler", f"Fehler im Prozess:\n{e}")

if __name__ == '__main__':
    main()
