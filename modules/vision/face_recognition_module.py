"""
MONO Face Recognition
Detect faces, recognize people, analyze emotions, and control access.
Uses OpenCV and face_recognition library.
"""

import os
import json
import cv2
import numpy as np
from pathlib import Path
from typing import Optional, List, Dict, Tuple
from datetime import datetime
from dataclasses import dataclass


@dataclass
class FaceData:
    """Data for a recognized face"""
    name: str
    encoding: np.ndarray
    added_date: str
    last_seen: Optional[str] = None
    confidence: float = 0.0


class FaceRecognition:
    """
    Face recognition system for MONO.

    Features:
    - Register new faces
    - Recognize people in real-time
    - Emotion detection
    - Age/gender estimation
    - Access control logging
    - Security alerts
    """

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent.parent / "config" / "face_data"

        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.known_faces_file = self.data_dir / "known_faces.json"
        self.known_faces: Dict[str, FaceData] = {}
        self.face_cascade = None
        self.emotion_model = None

        self._init_models()
        self._load_known_faces()

        print("  Face recognition initialized")

    def _init_models(self):
        """Initialize face detection models"""
        try:
            # Load OpenCV face detector
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)

            # Try to load face_recognition library
            import face_recognition as fr
            self.fr_available = True

        except ImportError:
            self.fr_available = False
            print("  Install face_recognition: pip install face-recognition")

        # Load emotion model (optional)
        try:
            emotion_model_path = self.data_dir / "emotion_model.h5"
            if emotion_model_path.exists():
                # Would load a pre-trained emotion model here
                pass
        except:
            pass

    def _load_known_faces(self):
        """Load known faces from disk"""
        if self.known_faces_file.exists():
            try:
                with open(self.known_faces_file, 'r') as f:
                    data = json.load(f)

                for name, face_data in data.items():
                    encoding = np.array(face_data['encoding'])
                    self.known_faces[name] = FaceData(
                        name=name,
                        encoding=encoding,
                        added_date=face_data.get('added_date', ''),
                        last_seen=face_data.get('last_seen')
                    )

                print(f"  Loaded {len(self.known_faces)} known faces")
            except Exception as e:
                print(f"  Could not load faces: {e}")

    def _save_known_faces(self):
        """Save known faces to disk"""
        data = {}
        for name, face in self.known_faces.items():
            data[name] = {
                'encoding': face.encoding.tolist(),
                'added_date': face.added_date,
                'last_seen': face.last_seen
            }

        with open(self.known_faces_file, 'w') as f:
            json.dump(data, f)

    # ─── Face Registration ─────────────────────────────────────

    def register_face(self, name: str, image_source: Optional[str] = None) -> str:
        """
        Register a new face.

        Args:
            name: Person's name
            image_source: Path to image, or None to use webcam
        """
        if not self.fr_available:
            return "face_recognition library not installed. Run: pip install face-recognition"

        import face_recognition as fr

        try:
            if image_source:
                # Load from file
                image = fr.load_image_file(image_source)
            else:
                # Capture from webcam
                image = self._capture_from_webcam("Look at the camera. Press SPACE to capture.")
                if image is None:
                    return "Capture cancelled."

            # Find face encoding
            face_encodings = fr.face_encodings(image)

            if len(face_encodings) == 0:
                return "No face detected in the image."

            if len(face_encodings) > 1:
                return f"Multiple faces detected. Please use an image with only one person."

            # Save encoding
            encoding = face_encodings[0]
            self.known_faces[name.lower()] = FaceData(
                name=name,
                encoding=encoding,
                added_date=datetime.now().isoformat()
            )
            self._save_known_faces()

            # Save reference image
            ref_image_path = self.data_dir / f"{name.lower()}.jpg"
            cv2.imwrite(str(ref_image_path), cv2.cvtColor(image, cv2.COLOR_RGB2BGR))

            return f"✅ Face registered: {name}"

        except Exception as e:
            return f"Registration error: {e}"

    def register_face_from_camera(self, name: str) -> str:
        """Convenience method to register from webcam"""
        return self.register_face(name, None)

    def delete_face(self, name: str) -> str:
        """Remove a registered face"""
        name_lower = name.lower()
        if name_lower in self.known_faces:
            del self.known_faces[name_lower]
            self._save_known_faces()

            # Remove reference image
            ref_image = self.data_dir / f"{name_lower}.jpg"
            if ref_image.exists():
                ref_image.unlink()

            return f"✅ Face removed: {name}"
        return f"Face not found: {name}"

    def list_faces(self) -> str:
        """List all registered faces"""
        if not self.known_faces:
            return "No faces registered. Say 'register face <name>' to add someone."

        output = ["👥 Registered Faces:"]
        for name, face in self.known_faces.items():
            last_seen = face.last_seen or "Never"
            output.append(f"  • {face.name} (added: {face.added_date[:10]}, last seen: {last_seen[:10] if last_seen != 'Never' else last_seen})")

        return "\n".join(output)

    # ─── Face Recognition ──────────────────────────────────────

    def recognize(self, image_source: Optional[str] = None, 
                  tolerance: float = 0.6) -> str:
        """
        Recognize faces in an image or from webcam.

        Args:
            image_source: Path to image, or None for webcam
            tolerance: Matching threshold (lower = stricter)
        """
        if not self.fr_available:
            return "face_recognition library not installed."

        if not self.known_faces:
            return "No faces registered. Register faces first."

        import face_recognition as fr

        try:
            if image_source:
                image = fr.load_image_file(image_source)
            else:
                image = self._capture_from_webcam("Look at the camera. Press SPACE to capture.")
                if image is None:
                    return "Capture cancelled."

            # Find all faces
            face_locations = fr.face_locations(image)
            face_encodings = fr.face_encodings(image, face_locations)

            if not face_encodings:
                return "No faces detected."

            results = []
            for face_encoding, face_location in zip(face_encodings, face_locations):
                # Compare with known faces
                matches = []
                for name, known_face in self.known_faces.items():
                    distance = fr.face_distance([known_face.encoding], face_encoding)[0]
                    matches.append((name, distance))

                # Find best match
                matches.sort(key=lambda x: x[1])
                best_match, best_distance = matches[0]

                if best_distance <= tolerance:
                    # Update last seen
                    self.known_faces[best_match].last_seen = datetime.now().isoformat()
                    self._save_known_faces()

                    confidence = (1 - best_distance) * 100
                    results.append(f"👤 {self.known_faces[best_match].name} (confidence: {confidence:.1f}%)")
                else:
                    results.append(f"❓ Unknown person (closest match: {self.known_faces[best_match].name} at {(1-best_distance)*100:.1f}%)")

            return "\n".join(results)

        except Exception as e:
            return f"Recognition error: {e}"

    def recognize_from_camera(self) -> str:
        """Recognize from webcam"""
        return self.recognize(None)

    # ─── Real-time Recognition ─────────────────────────────────

    def start_camera_monitor(self, duration: int = 30) -> str:
        """
        Start real-time face recognition from webcam.
        Press 'q' to quit, 's' to save screenshot.
        """
        if not self.fr_available:
            return "face_recognition library not installed."

        import face_recognition as fr

        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return "Could not open webcam."

        print(f"  Camera monitor started. Press 'q' to quit, 's' to save.")

        start_time = datetime.now()
        detected_faces = set()

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Convert to RGB for face_recognition
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # Find faces
                face_locations = fr.face_locations(rgb_frame)
                face_encodings = fr.face_encodings(rgb_frame, face_locations)

                for face_encoding, face_location in zip(face_encodings, face_locations):
                    top, right, bottom, left = face_location

                    # Compare with known faces
                    name = "Unknown"
                    color = (0, 0, 255)  # Red for unknown

                    for known_name, known_face in self.known_faces.items():
                        distance = fr.face_distance([known_face.encoding], face_encoding)[0]
                        if distance <= 0.6:
                            name = known_face.name
                            color = (0, 255, 0)  # Green for known
                            detected_faces.add(name)

                            # Update last seen
                            known_face.last_seen = datetime.now().isoformat()

                    # Draw rectangle and label
                    cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                    cv2.putText(frame, name, (left, top - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)

                # Show frame
                cv2.imshow('MONO Face Recognition', frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):
                    screenshot_path = self.data_dir / f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                    cv2.imwrite(str(screenshot_path), frame)
                    print(f"  Screenshot saved: {screenshot_path}")

                # Check duration
                if (datetime.now() - start_time).seconds > duration:
                    break

        finally:
            cap.release()
            cv2.destroyAllWindows()
            self._save_known_faces()

        if detected_faces:
            return f"👥 Detected: {', '.join(detected_faces)}"
        return "No known faces detected during monitoring."

    # ─── Emotion Detection ─────────────────────────────────────

    def detect_emotion(self, image_source: Optional[str] = None) -> str:
        """Detect emotions in a face"""
        # Basic emotion detection using OpenCV
        try:
            if image_source:
                image = cv2.imread(image_source)
            else:
                image = self._capture_from_webcam("Look at the camera for emotion detection.")
                if image is None:
                    return "Capture cancelled."

            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)

            if len(faces) == 0:
                return "No face detected."

            # Simple heuristic-based emotion detection
            # In production, use a trained deep learning model
            emotions = self._analyze_emotion_basic(gray, faces[0])

            return f"🎭 Detected emotions: {emotions}"

        except Exception as e:
            return f"Emotion detection error: {e}"

    def _analyze_emotion_basic(self, gray_image, face_rect) -> str:
        """Basic emotion analysis using facial features"""
        x, y, w, h = face_rect
        face_roi = gray_image[y:y+h, x:x+w]

        # Simple analysis based on face region intensities
        # This is a placeholder - real implementation would use a trained model
        mean_intensity = np.mean(face_roi)

        if mean_intensity > 150:
            return "Happy/Surprised (bright face detected)"
        elif mean_intensity < 100:
            return "Sad/Neutral (darker tones detected)"
        else:
            return "Neutral (balanced tones)"

    # ─── Security & Access Control ─────────────────────────────

    def security_check(self, authorized_names: List[str]) -> str:
        """Check if authorized person is present"""
        result = self.recognize_from_camera()

        for name in authorized_names:
            if name.lower() in result.lower():
                return f"✅ Authorized: {name} detected."

        return "⚠️  No authorized person detected."

    def log_access(self, name: str, event: str = "entry") -> str:
        """Log an access event"""
        log_file = self.data_dir / "access_log.txt"
        timestamp = datetime.now().isoformat()

        with open(log_file, 'a') as f:
            f.write(f"{timestamp} | {event.upper()} | {name}\n")

        return f"📝 Access logged: {name} - {event}"

    def get_access_log(self, limit: int = 20) -> str:
        """Get recent access log"""
        log_file = self.data_dir / "access_log.txt"

        if not log_file.exists():
            return "No access log found."

        with open(log_file, 'r') as f:
            lines = f.readlines()

        output = ["📋 Recent Access Log:"]
        for line in lines[-limit:]:
            output.append(f"  {line.strip()}")

        return "\n".join(output)

    # ─── Helper Methods ────────────────────────────────────────

    def _capture_from_webcam(self, instruction: str = "Press SPACE to capture, ESC to cancel") -> Optional[np.ndarray]:
        """Capture a frame from webcam"""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("  Could not open webcam.")
            return None

        print(f"  {instruction}")

        captured_frame = None

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Show instruction on frame
                cv2.putText(frame, instruction, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                cv2.imshow('MONO Camera', frame)

                key = cv2.waitKey(1) & 0xFF
                if key == 32:  # SPACE
                    captured_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    break
                elif key == 27:  # ESC
                    break

        finally:
            cap.release()
            cv2.destroyAllWindows()

        return captured_frame

    def capture_photo(self, filename: Optional[str] = None) -> str:
        """Take a photo with webcam"""
        frame = self._capture_from_webcam("Press SPACE to take photo, ESC to cancel.")

        if frame is None:
            return "Photo capture cancelled."

        if not filename:
            filename = f"photo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"

        filepath = self.data_dir / filename
        cv2.imwrite(str(filepath), cv2.cvtColor(frame, cv2.COLOR_RGB2BGR))

        return f"📸 Photo saved: {filepath}"
