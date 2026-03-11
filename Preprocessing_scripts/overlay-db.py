import cv2
import os
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from tqdm import tqdm


Base = declarative_base()

class VideoFile(Base):
    __tablename__ = 'video_files'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

engine = create_engine('sqlite:///video_files.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

def overlay_text_on_videos_and_update_db(source_folder, output_folder):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)


    video_files = [f for f in os.listdir(source_folder) if f.endswith(('.mp4', '.avi', '.mov'))]
    total_videos = len(video_files)
    

    for filename in tqdm(video_files, total=total_videos, desc="Processing Videos"):
        base_filename = os.path.splitext(filename)[0]
        

        exists = session.query(VideoFile).filter(VideoFile.name == base_filename).first()
        if not exists:
            video_file = VideoFile(name=base_filename)
            session.add(video_file)
            session.commit()

        input_path = os.path.join(source_folder, filename)
        output_path = os.path.join(output_folder, base_filename + ".mp4") 
        cap = cv2.VideoCapture(input_path)
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        fourcc = cv2.VideoWriter_fourcc(*'X264') if cv2.VideoWriter_fourcc(*'X264') else cv2.VideoWriter_fourcc(*'mp4v')
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            cv2.putText(frame, base_filename, (width - 400, 50), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 3, cv2.LINE_AA)
            out.write(frame)
        
        cap.release()
        out.release()


source_folder = r"C:\Users\Tejas\Downloads\new-videos"
output_folder = r"C:\Users\Tejas\Downloads\new-videos\out"
overlay_text_on_videos_and_update_db(source_folder, output_folder)
