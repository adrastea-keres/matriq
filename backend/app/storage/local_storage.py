from pathlib import Path
import shutil

class LocalStorage:

    def __init__(self, base_dir="storage"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def upload(self, file, filename):
        destination = self.base_dir / filename

        with destination.open("wb") as f:
            shutil.copyfileobj(file, f)

        return str(destination)

    def download(self, filename):
        path = self.base_dir / filename

        if not path.is_relative_to(self.base_dir.resolve()):
            raise ValueError("Invalid file path")

        if not path.exists():
            raise FileNotFoundError("File not found")

        return path

    def delete(self, filename):
        path = self.base_dir / filename

        if not path.is_relative_to(self.base_dir.resolve()):
            raise ValueError("Invalid file path")

        if not path.exists():
            raise FileNotFoundError("File not found")

        path.unlink()

# The dataset download implementation should look like this
"""
@app.get("/download/{filename}")
def download_file(filename: str):

    try:
        file_path = storage.download(filename)

        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/octet-stream"
        )

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )
"""