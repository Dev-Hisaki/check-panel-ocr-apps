import cv2
import pytesseract
from counter_handler import CounterHandler

# Configure Tesseract executable path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class OcrProcessor:
    def __init__(self):
        # Language setting for Tesseract
        self.language = 'eng+kor'
        self.counter = CounterHandler()

    def process_image(self, frame_to_scan):
        """
        Process the given image frame and return the preview image with bounding boxes
        and a list of log entries instead of updating UI directly.
        """
        log_entries = [] 
        preview_image_with_boxes = frame_to_scan.copy()
        
        # Start OCR processing
        try:
            data = pytesseract.image_to_data(
                frame_to_scan, 
                lang=self.language,
                output_type=pytesseract.Output.DICT
            )
            
            # Instead of calling add_log_entry, we append to log_entries
            log_entries.append("=== Result ===") 
            found_text = False
            
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                score = int(data['conf'][i])
                text = data['text'][i].strip()
                # self.export_to_txt(text)
                
                if score > 0 and text:
                    found_text = True
                    compare_result = self.compare_text(text)
                    (x, y, w, h) = (data['left'][i], data['top'][i], data['width'][i], data['height'][i])
                    log_msg = "Text: '{}' | \tScore: {}% | \tx={} y={} | Result: {}".format(text, score, x, y, compare_result)
                    
                    log_entries.append(log_msg) 
                    
                    cv2.rectangle(preview_image_with_boxes, (x, y), (x + w, y + h), (0, 255, 0), 2)
            
            if not found_text:
                log_entries.append("No text detected.")
                        
            log_entries.append("====================================\n")

        except Exception as e:
            log_entries.append(f"Failed to run tesseract: {e}")

        return preview_image_with_boxes, log_entries

    def compare_text(self, text):
        refs = ['fridge', 'express', 'freeze', 'wifi']
        ok_target = len(refs)
        ok = 0
        processed_text = text.lower().strip('* ').replace('-', '')

        for ref in refs:
            if ref == processed_text:
                ok = ok + 1
                return

        if ok == ok_target:
            self.counter.increment(1, 1, 0)
        else:
            self.counter.increment(1, 0, 1)