"""
MONO Screen Capture
Take screenshots, record screen, analyze screen content.
"""

import os
from pathlib import Path
from datetime import datetime
from typing import Optional


class ScreenCapture:
    """Screen capture and analysis for MONO"""

    def __init__(self, save_dir: Optional[str] = None):
        if save_dir is None:
            save_dir = Path.home() / "Pictures" / "MONO_Screenshots"

        self.save_dir = Path(save_dir)
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def screenshot(self, filename: Optional[str] = None, 
                   region: Optional[tuple] = None) -> str:
        """Take a screenshot"""
        if not filename:
            filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

        filepath = self.save_dir / filename

        try:
            import pyautogui

            if region:
                screenshot = pyautogui.screenshot(region=region)
            else:
                screenshot = pyautogui.screenshot()

            screenshot.save(str(filepath))
            return f"📸 Screenshot saved: {filepath}"

        except ImportError:
            # Fallback for Windows
            try:
                from PIL import ImageGrab
                screenshot = ImageGrab.grab(bbox=region)
                screenshot.save(str(filepath))
                return f"📸 Screenshot saved: {filepath}"
            except Exception as e:
                return f"Screenshot failed: {e}"
        except Exception as e:
            return f"Screenshot error: {e}"

    def screenshot_window(self, window_title: str) -> str:
        """Screenshot a specific window"""
        try:
            import pygetwindow as gw
            window = gw.getWindowsWithTitle(window_title)[0]
            window.activate()

            import time
            time.sleep(0.5)

            bbox = (window.left, window.top, window.right, window.bottom)
            return self.screenshot(region=bbox)

        except ImportError:
            return "Install pygetwindow: pip install pygetwindow"
        except Exception as e:
            return f"Window screenshot error: {e}"

    def analyze_screen(self, question: str = "What do you see on the screen?") -> str:
        """Take screenshot and analyze with AI vision"""
        result = self.screenshot("temp_analysis.png")

        if "saved" not in result:
            return result

        filepath = self.save_dir / "temp_analysis.png"

        # Try OpenAI vision
        try:
            from core.ai_models.openai_client import OpenAIClient
            client = OpenAIClient()
            return client.analyze_image(str(filepath), question)
        except:
            pass

        # Try Google vision
        try:
            from core.ai_models.google_client import GoogleClient
            client = GoogleClient()
            return client.generate_image_description(str(filepath))
        except:
            pass

        return f"Screenshot taken but no AI vision available. Saved to: {filepath}"

    def record_screen(self, duration: int = 10, fps: int = 10) -> str:
        """Record screen video"""
        try:
            import cv2
            import numpy as np
            import pyautogui

            filename = f"recording_{datetime.now().strftime('%Y%m%d_%H%M%S')}.avi"
            filepath = self.save_dir / filename

            screen_size = pyautogui.size()
            fourcc = cv2.VideoWriter_fourcc(*"XVID")
            out = cv2.VideoWriter(str(filepath), fourcc, fps, screen_size)

            import time
            start_time = time.time()
            frames = 0

            while time.time() - start_time < duration:
                img = pyautogui.screenshot()
                frame = np.array(img)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                out.write(frame)
                frames += 1
                time.sleep(1/fps)

            out.release()
            return f"🎥 Screen recording saved: {filepath} ({frames} frames, {duration}s)"

        except ImportError:
            return "Install opencv-python: pip install opencv-python"
        except Exception as e:
            return f"Recording error: {e}"
