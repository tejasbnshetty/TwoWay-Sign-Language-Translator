from flask import Flask, request, jsonify,render_template,url_for
import cv2
import numpy as np
from tensorflow import keras
import pandas as pd
import itertools
import copy
import string
from google.protobuf.json_format import MessageToDict
import mediapipe as mp
import speech_recognition as sr
from googletrans import Translator
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer,PorterStemmer

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

app = Flask(__name__)

Base = declarative_base()

class VideoFile(Base):
    __tablename__ = 'video_files'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

engine = create_engine('sqlite:///video_files.db')
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()


# app = Flask(__name__)
model = keras.models.load_model("model.h5")
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/sign_to_speech')
def sign_to_speech():
    return render_template('sign_to_speech.html')


mp_hands = mp.solutions.hands
hands = mp_hands.Hands(model_complexity=0, max_num_hands=2, min_detection_confidence=0.5, min_tracking_confidence=0.5)
alphabet =  ['1','2','3','4','5','6','7','8','9']
alphabet += list(string.ascii_uppercase)

def calc_landmark_list(image, landmarks):
    image_width, image_height = image.shape[1], image.shape[0]
    landmark_point = []
    for _, landmark in enumerate(landmarks.landmark):
        landmark_x = min(int(landmark.x * image_width), image_width - 1)
        landmark_y = min(int(landmark.y * image_height), image_height - 1)
        landmark_point.append([landmark_x, landmark_y])
    return landmark_point

def pre_process_landmark(landmark_list):
    temp_landmark_list = copy.deepcopy(landmark_list)
    base_x, base_y = 0, 0
    for index, landmark_point in enumerate(temp_landmark_list):
        if index == 0:
            base_x, base_y = landmark_point[0], landmark_point[1]
        temp_landmark_list[index][0] = temp_landmark_list[index][0] - base_x
        temp_landmark_list[index][1] = temp_landmark_list[index][1] - base_y
    temp_landmark_list = list(
        itertools.chain.from_iterable(temp_landmark_list))
    max_value = max(list(map(abs, temp_landmark_list)))
    def normalize_(n):
        return n / max_value
    temp_landmark_list = list(map(normalize_, temp_landmark_list))

    return temp_landmark_list

@app.route('/process_frame', methods=['POST'])
def process_frame():
    if 'frame' not in request.files:
        return jsonify({"error": "Missing 'frame' in the request"}), 400
    file_str = request.files['frame'].read()
    nparr = np.frombuffer(file_str, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)
    
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            landmarks = MessageToDict(hand_landmarks)['landmark']
            landmark_list = calc_landmark_list(img, hand_landmarks)
            pre_processed_landmark_list = pre_process_landmark(landmark_list)

            df = pd.DataFrame([pre_processed_landmark_list])
            predictions = model.predict(df)
            predicted_class = np.argmax(predictions, axis=1)[0]
            detected_sign = alphabet[predicted_class]
            return jsonify({"sign": detected_sign})
    return jsonify({"sign": " "})

nltk.download('stopwords')
nltk.download('punkt')      
nltk.download('wordnet')
nltk.download('omw-1.4')  

wnl = WordNetLemmatizer()

@app.route('/speech_to_sign', methods=['GET'])
def speech_to_sign():
    return render_template('speech_to_sign.html')

@app.route('/convert_speech_to_text', methods=['POST'])
def convert_speech_to_text():
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    r = sr.Recognizer()
    with sr.AudioFile(file) as source:
        audio_data = r.record(source)
        try:
            text = r.recognize_google(audio_data, language="kn-IN")
        except sr.UnknownValueError:
            return jsonify({"error": "Speech recognition could not understand audio"}), 400
        except sr.RequestError as e:    
            return jsonify({"error": "Could not request results; {0}".format(e)}), 500
    translator = Translator()
    translated_text = translator.translate(text, src='kn', dest='en').text
    return jsonify({"text": translated_text})

@app.route('/fetch_sign_videos', methods=['POST'])
def fetch_sign_videos():
    data = request.get_json()
    text = data.get('text', '')
    processed_keywords = process_text(text)
    video_files = map_keywords_to_videos(processed_keywords)
    return jsonify({"videos": video_files})

def process_text(text):
    stop_words = ['@', '#', "http", ":", "is", "the", "are", "am", "a", "it", "was", "were", "an", "and",",", ".", "?", "!", ";", "/"]
    tokens = word_tokenize(text)
    lemmed = [wnl.lemmatize(word) for word in tokens]
    processed = []
    for i in lemmed:
        if i.lower() in {"i", "me"}:
            processed.append("me")
        elif i.lower() not in stop_words:
            processed.append(i.lower())
    
    return processed

def map_keywords_to_videos(keywords):
    tokens_sign_lan = []
    for word in keywords:
        video_name = word
        video_file = session.query(VideoFile).filter(VideoFile.name == video_name).first()
        if video_file:
            video_name = word + ".mp4"
            video_url = url_for('static', filename=f"modified_videos_half/{video_name}")
            tokens_sign_lan.append(video_url)
        else:
            for char in word:
                char_video = char
                char_video_file = session.query(VideoFile).filter(VideoFile.name == char_video).first()
                if char_video_file:
                    char_video = char + ".mp4"
                    video_url = url_for('static', filename=f"modified_videos_half/{char_video}")
                    tokens_sign_lan.append(video_url)
                else:
                    continue
    return tokens_sign_lan


if __name__ == '__main__':
    app.run(debug=True)
