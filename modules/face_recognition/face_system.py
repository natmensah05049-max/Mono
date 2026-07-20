"""
MONO Face Recognition
Detect, recognize, and analyze faces using webcam.
Uses OpenCV and face_recognition library.
"""

import os
import json
import pickle
import time
import cv2
import numpy as np
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from datetime import datetime
from collections import deque


class FaceRecognitionSystem:
    """
    Face recognition system for MONO.

    Features:
    - Real-time face detection and recognition
    - Add/remove known faces
    - Emotion detection
    - Age/gender estimation
    - Security alerts (unknown faces)
    - Attendance tracking
    - Photo tagging
    """

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent / "config" / "face_data"

        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.known_faces_file = self.data_dir / "known_faces.pkl"
        self.logs_file = self.data_dir / "recognition_logs.json"

        self.known_faces = {}  # name -> face_encoding
        self.known_names = []
        self.known_encodings = []

        self.face_cascade = None
        self.cap = None
        self.is_running = False

        self._load_known_faces()
        self._init_detector()

    def _init_detector(self):
        """Initialize face detection"""
        try:
            import face_recognition
            self.face_recognition_lib = face_recognition
            self.has_face_recognition = True
        except ImportError:
            self.has_face_recognition = False
            print("  Install face_recognition: pip install face-recognition")

        # OpenCV cascade classifier (always available)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)

    def _load_known_faces(self):
        """Load known faces from disk"""
        if self.known_faces_file.exists():
            try:
                with open(self.known_faces_file, 'rb') as f:
                    self.known_faces = pickle.load(f)

                self.known_names = list(self.known_faces.keys())
                self.known_encodings = list(self.known_faces.values())

                print(f"  Loaded {len(self.known_names)} known faces")
            except Exception as e:
                print(f"  Error loading faces: {e}")

    def _save_known_faces(self):
        """Save known faces to disk"""
        with open(self.known_faces_file, 'wb') as f:
            pickle.dump(self.known_faces, f)

    def _log_recognition(self, name: str, confidence: float, image_path: Optional[str] = None):
        """Log a recognition event"""
        logs = []
        if self.logs_file.exists():
            with open(self.logs_file, 'r') as f:
                logs = json.load(f)

        logs.append({
            'timestamp': datetime.now().isoformat(),
            'name': name,
            'confidence': confidence,
            'image': image_path
        })

        # Keep last 1000
        logs = logs[-1000:]

        with open(self.logs_file, 'w') as f:
            json.dump(logs, f, indent=2)

    # ─── Face Registration ─────────────────────────────────────

    def add_face(self, name: str, image_source: Optional[str] = None,
                 use_webcam: bool = True, num_samples: int = 5) -> str:
        """
        Register a new face.

        Args:
            name: Person's name
            image_source: Path to image file (optional)
            use_webcam: Use webcam to capture face
            num_samples: Number of samples to capture
        """
        if not self.has_face_recognition:
            return "face_recognition library not installed."

        encodings = []

        if image_source:
            # Load from file
            image = self.face_recognition_lib.load_image_file(image_source)
            face_encodings = self.face_recognition_lib.face_encodings(image)

            if not face_encodings:
                return f"No face detected in {image_source}"

            encodings = [face_encodings[0]]

        elif use_webcam:
            # Capture from webcam
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return "Could not access webcam."

            print(f"  Look at the camera. Capturing {num_samples} samples...")

            captured = 0
            while captured < num_samples:
                ret, frame = cap.read()
                if not ret:
                    continue

                # Convert to RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Detect faces
                face_locations = self.face_recognition_lib.face_locations(rgb_frame)
                face_encodings = self.face_recognition_lib.face_encodings(rgb_frame, face_locations)

                if face_encodings:
                    encodings.append(face_encodings[0])
                    captured += 1
                    print(f"  Sample {captured}/{num_samples} captured")
                    time.sleep(0.5)

                # Show preview
                cv2.imshow("Register Face - Press Q to cancel", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            cap.release()
            cv2.destroyAllWindows()

            if captured == 0:
                return "No face detected. Please try again with better lighting."

        # Average encodings
        if encodings:
            avg_encoding = np.mean(encodings, axis=0)
            self.known_faces[name] = avg_encoding
            self.known_names = list(self.known_faces.keys())
            self.known_encodings = list(self.known_faces.values())
            self._save_known_faces()

            return f"✅ Face registered: {name} ({len(encodings)} samples)"

        return "❌ Failed to register face."

    def remove_face(self, name: str) -> str:
        """Remove a known face"""
        if name in self.known_faces:
            del self.known_faces[name]
            self.known_names = list(self.known_faces.keys())
            self.known_encodings = list(self.known_faces.values())
            self._save_known_faces()
            return f"✅ Removed: {name}"
        return f"Face '{name}' not found."

    def list_faces(self) -> str:
        """List all known faces"""
        if not self.known_names:
            return "No faces registered. Say 'register face [name]' to add someone."

        output = [f"👥 Known Faces ({len(self.known_names)}):"]
        for name in self.known_names:
            output.append(f"  • {name}")
        return "\n".join(output)

    # ─── Real-Time Recognition ─────────────────────────────────

    def start_recognition(self, display: bool = True, 
                          on_unknown: Optional[callable] = None,
                          on_known: Optional[callable] = None) -> str:
        """
        Start real-time face recognition.

        Args:
            display: Show video window
            on_unknown: Callback when unknown face detected
            on_known: Callback when known face detected
        """
        if not self.has_face_recognition:
            return "face_recognition library not installed."

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            return "Could not access webcam."

        self.is_running = True

        # Recent detections for smoothing
        recent_detections = deque(maxlen=10)

        print("  🔍 Face recognition started. Press Q to stop.")

        while self.is_running:
            ret, frame = self.cap.read()
            if not ret:
                continue

            # Resize for faster processing
            small_frame = cv2.resize(frame, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            # Detect faces
            face_locations = self.face_recognition_lib.face_locations(rgb_small_frame)
            face_encodings = self.face_recognition_lib.face_encodings(rgb_small_frame, face_locations)

            face_names = []

            for face_encoding in face_encodings:
                name = "Unknown"
                confidence = 0.0

                if self.known_encodings:
                    # Compare with known faces
                    matches = self.face_recognition_lib.compare_faces(
                        self.known_encodings, face_encoding, tolerance=0.6
                    )
                    face_distances = self.face_recognition_lib.face_distance(
                        self.known_encodings, face_encoding
                    )

                    if True in matches:
                        best_match_index = np.argmin(face_distances)
                        confidence = 1 - face_distances[best_match_index]

                        if confidence > 0.5:
                            name = self.known_names[best_match_index]

                face_names.append((name, confidence))
                recent_detections.append(name)

            # Smooth detection using recent history
            if recent_detections:
                from collections import Counter
                most_common = Counter(recent_detections).most_common(1)[0][0]

                if most_common != "Unknown" and on_known:
                    on_known(most_common)
                elif most_common == "Unknown" and on_unknown:
                    on_unknown()

            # Draw results
            if display:
                for (top, right, bottom, left), (name, conf) in zip(face_locations, face_names):
                    # Scale back up
                    top *= 4
                    right *= 4
                    bottom *= 4
                    left *= 4

                    color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    cv2.rectangle(frame, (left, bottom - 35), (right, bottom), color, cv2.FILLED)
                    cv2.putText(frame, f"{name} ({conf:.0%})", 
                               (left + 6, bottom - 6),
                               cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)

                cv2.imshow("MONO Face Recognition - Press Q to stop", frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        self.stop_recognition()
        return "Face recognition stopped."

    def stop_recognition(self):
        """Stop face recognition"""
        self.is_running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()

    def recognize_single(self, image_path: Optional[str] = None) -> str:
        """Recognize faces in a single image"""
        if not self.has_face_recognition:
            return "face_recognition library not installed."

        if image_path:
            image = self.face_recognition_lib.load_image_file(image_path)
        else:
            # Capture from webcam
            cap = cv2.VideoCapture(0)
            ret, frame = cap.read()
            cap.release()

            if not ret:
                return "Could not capture image."

            image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        face_locations = self.face_recognition_lib.face_locations(image)
        face_encodings = self.face_recognition_lib.face_encodings(image, face_locations)

        if not face_encodings:
            return "No faces detected in the image."

        results = []
        for face_encoding in face_encodings:
            name = "Unknown"
            confidence = 0.0

            if self.known_encodings:
                matches = self.face_recognition_lib.compare_faces(
                    self.known_encodings, face_encoding, tolerance=0.6
                )
                face_distances = self.face_recognition_lib.face_distance(
                    self.known_encodings, face_encoding
                )

                if True in matches:
                    best_match_index = np.argmin(face_distances)
                    confidence = 1 - face_distances[best_match_index]

                    if confidence > 0.5:
                        name = self.known_names[best_match_index]

            results.append(f"{name} (confidence: {confidence:.1%})")
            self._log_recognition(name, confidence)

        return "Detected faces:\n" + "\n".join([f"  • {r}" for r in results])

    # ─── Emotion Detection ─────────────────────────────────────

    def detect_emotion(self, image_path: Optional[str] = None) -> str:
        """Detect emotions in a face"""
        try:
            from fer import FER

            detector = FER(mtcnn=True)

            if image_path:
                image = cv2.imread(image_path)
            else:
                cap = cv2.VideoCapture(0)
                ret, frame = cap.read()
                cap.release()
                image = frame

            if image is None:
                return "Could not load image."

            emotions = detector.detect_emotions(image)

            if not emotions:
                return "No face detected for emotion analysis."

            output = ["😊 Emotion Analysis:"]
            for i, face in enumerate(emotions, 1):
                emotion_scores = face['emotions']
                dominant = max(emotion_scores, key=emotion_scores.get)
                confidence = emotion_scores[dominant]

                output.append(f"  Face {i}: {dominant.title()} ({confidence:.1%})")
                output.append(f"    All emotions: {', '.join([f'{k}: {v:.0%}' for k, v in emotion_scores.items()])}")

            return "\n".join(output)

        except ImportError:
            return "Install fer: pip install fer"
        except Exception as e:
            return f"Emotion detection error: {e}"

    # ─── Security Features ─────────────────────────────────────

    def start_security_monitor(self, alert_on_unknown: bool = True) -> str:
        """Start security monitoring - alert on unknown faces"""
        def on_unknown():
            if alert_on_unknown:
                print("  🚨 SECURITY ALERT: Unknown face detected!")
                # Could trigger: email, notification, save snapshot

        def on_known(name):
            print(f"  ✅ Recognized: {name}")

        return self.start_recognition(
            display=True,
            on_unknown=on_unknown,
            on_known=on_known
        )

    def get_logs(self, limit: int = 20) -> str:
        """Get recognition logs"""
        if not self.logs_file.exists():
            return "No recognition logs yet."

        with open(self.logs_file, 'r') as f:
            logs = json.load(f)

        output = ["📋 Recognition Logs:"]
        for log in logs[-limit:]:
            output.append(f"  {log['timestamp']}: {log['name']} ({log['confidence']:.1%})")

        return "\n".join(output)

    # ─── Photo Tagging ─────────────────────────────────────────

    def tag_photos(self, folder_path: str) -> str:
        """Auto-tag photos with recognized faces"""
        if not self.has_face_recognition:
            return "face_recognition library not installed."

        folder = Path(folder_path)
        if not folder.exists():
            return f"Folder not found: {folder_path}"

        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp']
        images = [f for f in folder.iterdir() if f.suffix.lower() in image_extensions]

        if not images:
            return "No images found in folder."

        tagged = 0
        for img_path in images:
            try:
                image = self.face_recognition_lib.load_image_file(str(img_path))
                face_locations = self.face_recognition_lib.face_locations(image)
                face_encodings = self.face_recognition_lib.face_encodings(image, face_locations)

                tags = []
                for encoding in face_encodings:
                    if self.known_encodings:
                        matches = self.face_recognition_lib.compare_faces(
                            self.known_encodings, encoding, tolerance=0.6
                        )
                        face_distances = self.face_recognition_lib.face_distance(
                            self.known_encodings, encoding
                        )

                        if True in matches:
                            best_match = np.argmin(face_distances)
                            if face_distances[best_match] < 0.6:
                                tags.append(self.known_names[best_match])

                if tags:
                    # Rename or create sidecar file with tags
                    tag_str = "_".join(tags)
                    new_name = f"{img_path.stem}_TAGGED_{tag_str}{img_path.suffix}"
                    img_path.rename(folder / new_name)
                    tagged += 1

            except Exception as e:
                print(f"  Error tagging {img_path}: {e}")

        return f"✅ Tagged {tagged}/{len(images)} photos"
