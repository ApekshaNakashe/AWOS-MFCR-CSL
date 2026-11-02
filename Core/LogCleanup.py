import datetime
import os
import stat
from PyQt5.QtCore import QRunnable, QThreadPool, QTimer  # Or PyQt6 / PySide6
from ui.accessfile import unlock_file,lock_file
import time

# 1. Background Worker for Threading
class LogCleanupRunnable(QRunnable):

  def __init__(self, log_dir):
    super().__init__()
    self.log_dir = log_dir

  def run(self):
    """Runs entirely in the background thread (no UI freezing)."""
    try:
      cutoff = datetime.datetime.now() - datetime.timedelta(days=183)

      if not os.path.exists(self.log_dir):
        return

      for filename in os.listdir(self.log_dir):
        if not filename.lower().endswith(".awos"):
          continue

        filepath = os.path.join(self.log_dir, filename)

        try:
          file_time = datetime.datetime.fromtimestamp(os.path.getmtime(filepath))

          # Only files older than 6 months (183 days)
          if file_time < cutoff:

            # Unlock the file first
            try:
              unlock_file(filepath)
              time.sleep(0.3)
            except Exception:
              pass

            # Make writable (Ignore WinError 5 if file is locked/busy)
            try:
              os.chmod(filepath, stat.S_IWRITE)
            except OSError as e:
              if e.winerror != 5:
                print(f"Chmod error {filename}: {e}")

            # Delete file
            deleted = False
            for attempt in range(3):
              try:
                os.path.isfile(filepath)
                os.remove(filepath)
                print(f"Deleted old log: {filename}")
                deleted = True
                break
              except Exception as e:
                if attempt < 2:
                  time.sleep(0.1)  # Wait 100ms and retry
                else:
                  print(f"Delete error {filename}: {e}")
        except Exception as e:
          print(f"File check error {filename}: {e}")

    except Exception as e:
      print("Cleanup Error:", e)