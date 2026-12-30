import logging
import os
from datetime import datetime

log_dir = os.path.join(os.path.dirname(__file__), 'logs')
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
log_file = os.path.join(log_dir, f'{os.path.basename(__file__)}__{datetime.now().strftime('%Y%m%d_%H%M%S')}.log')
ocr_logger = logging.getLogger('ocr_document_manager')
ocr_logger.setLevel(logging.INFO)
if not ocr_logger.handlers:
    fh = logging.FileHandler(log_file)
    fh.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
    ocr_logger.addHandler(fh)
    sh = logging.StreamHandler()
    sh.setFormatter(logging.Formatter('%(levelname)s: %(message)s'))
    ocr_logger.addHandler(sh)

def extract_text_from_image(image_path):
    ocr_logger.info(f'Versuche Text aus Bild zu extrahieren: {image_path}')
    print(f'TODO: Implementiere OCR für Bild: {image_path}')
    return 'Beispieltext aus Bild ' + os.path.basename(image_path)

def extract_text_from_youtube(video_url):
    ocr_logger.info(f'Versuche Text/Transkript von YouTube zu extrahieren: {video_url}')
    print(f'TODO: Implementiere YouTube-Extraktion für: {video_url}')
    return 'Beispieltext aus YouTube Video ' + video_url

def summarize_text_with_ai(text):
    ocr_logger.info('Versuche Text mit KI zusammenzufassen...')
    if not text or text.startswith('Kein Text') or text.startswith('Fehler bei'):
        ocr_logger.warning(f'Kein gültiger Text zum Zusammenfassen vorhanden: {text}')
        return 'Kein gültiger Text zum Zusammenfassen vorhanden.'
    print(f'TODO: Implementiere KI-Zusammenfassung für Text (Auszug): {text[:50]}...')
    return 'KI Zusammenfassung von: ' + text[:30] + '...'

def run_ocr_workflow():
    ocr_logger.info('OCR Dokumentenmanager Workflow gestartet.')
    results_md_content = f'# OCR Dokumentenmanager Ergebnisse - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n'
    while True:
        print('\n--- OCR Dokumentenmanager ---')
        print('1. Bilddatei verarbeiten')
        print('2. YouTube Video verarbeiten')
        print('b. Zurück zum Entwickler-Menü')
        choice = input('OCR Aktion: ').strip().lower()
        text_to_summarize = None
        source_description = ''
        if choice == '1':
            image_path = input('Pfad zur Bilddatei: ').strip()
            if os.path.exists(image_path):
                text_to_summarize = extract_text_from_image(image_path)
                source_description = f'Bild: `{image_path}`'
            else:
                print(f'Datei nicht gefunden: {image_path}')
                ocr_logger.warning(f'Bilddatei nicht gefunden: {image_path}')
                continue
        elif choice == '2':
            video_url = input('YouTube Video URL: ').strip()
            text_to_summarize = extract_text_from_youtube(video_url)
            source_description = f'YouTube Video: `{video_url}`'
        elif choice == 'b':
            ocr_logger.info('OCR Dokumentenmanager Workflow beendet.')
            break
        else:
            print('Ungültige Auswahl.')
            ocr_logger.warning(f'Ungültige OCR-Aktion: {choice}')
            continue
        if text_to_summarize:
            print(f'\nExtrahierter Text (Auszug):\n{text_to_summarize[:200]}...\n')
            results_md_content += f'## Quelle: {source_description}\n'
            results_md_content += f'### Extrahierter Text (Auszug):\n\n'
        if input('Text mit KI zusammenfassen? (j/N): ').lower() == 'j':
            summary = summarize_text_with_ai(text_to_summarize)
            print(f'\nKI Zusammenfassung:\n{summary}\n')
            results_md_content += f'### KI Zusammenfassung:\n'
        elif choice in ['1', '2']:
            print('Kein Text extrahiert oder Fehler bei der Extraktion.')
            ocr_logger.warning(f"Kein Text für Quelle '{source_description}' extrahiert.")
    md_filename = os.path.join(os.path.dirname(__file__), f'{os.path.splitext(os.path.basename(__file__))[0]}_results.md')
    with open(md_filename, 'w', encoding='utf-8') as f:
        f.write(results_md_content)
    ocr_logger.info(f'OCR Ergebnisse gespeichert in: {md_filename}')
    print(f'OCR Ergebnisse gespeichert in: {md_filename}')
if __name__ == '__main__':
    run_ocr_workflow()
