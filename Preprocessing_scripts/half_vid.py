import cv2
import os
import re
from tqdm import tqdm  

def halve_video_length(source_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    pattern = re.compile(r'^[a-zA-Z0-9]\.mp4$')

    files_to_process = [f for f in os.listdir(source_folder) if f.endswith(('.mp4', '.avi', '.mov'))
                        and not pattern.match(f)]

    for filename in tqdm(files_to_process, desc="Processing Videos"):
        input_path = os.path.join(source_folder, filename)
        output_path = os.path.join(output_folder, filename)

        cap = cv2.VideoCapture(input_path)
        if not cap.isOpened():
            print(f"Failed to open {filename}")
            continue

        fps = int(cap.get(cv2.CAP_PROP_FPS))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        new_frame_count = frame_count // 2

        fourcc = cv2.VideoWriter_fourcc(*'X264') if cv2.VideoWriter_fourcc(*'X264') else cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

        frame_num = 0
        while frame_num < new_frame_count:
            ret, frame = cap.read()
            if not ret:
                break
            out.write(frame)
            frame_num += 1

        cap.release()
        out.release()

source_folder = r"C:\Users\Tejas\Downloads\new-videos"
output_folder = r"C:\Users\Tejas\Downloads\new-videos\out"
halve_video_length(source_folder, output_folder)
