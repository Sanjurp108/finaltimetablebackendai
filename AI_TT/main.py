import pathlib
import logging
import shutil
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# --- Import your AI engine ---
# Make sure tt_ai.py is in the same directory as main.py
import tt_ai

# --- Basic Setup ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Timetable API",
    description="API to generate, publish, list, and download timetables."
)

# --- Directory Configuration ---
BASE_DIR = pathlib.Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
DEPT_TIMETABLES_DIR = RESULTS_DIR / "dept_timetables" # Specific dir for download

# --- Pydantic Models ---
class FileList(BaseModel):
    files: list[str] = Field(..., description="A list of available timetable filenames.")

# --- Application Startup Logic ---
@app.on_event("startup")
def on_startup():
    """Create necessary directories on startup."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    DEPT_TIMETABLES_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("All necessary directories are ready.")

# --- <<< NEW ENDPOINT TO HANDLE FILE UPLOAD >>> ---
@app.post("/generate-and-publish")
async def generate_and_publish(file: UploadFile = File(...)):
    """
    Accepts a CSV file, processes it using the AI engine,
    and saves the results.
    """
    # Create a temporary path to save the uploaded file
    temp_dir = BASE_DIR / "temp"
    temp_dir.mkdir(exist_ok=True)
    temp_file_path = temp_dir / file.filename

    try:
        # Save the uploaded file to the temporary location
        with temp_file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"File '{file.filename}' uploaded successfully.")

        # --- Run the AI engine on the uploaded file ---
        # The output from the engine will go into the 'results' directory
        logger.info("Processing file with the timetable engine...")
        tt_ai.process_file(path=str(temp_file_path), outdir=str(RESULTS_DIR))
        logger.info("File processing complete.")

        return {
            "success": True,
            "message": f"Timetable from '{file.filename}' generated successfully."
        }
    except Exception as e:
        logger.error(f"An error occurred during file processing: {e}")
        # Raise an HTTPException to send a 500 Internal Server Error to the client
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # --- Clean up ---
        # Close the uploaded file and delete the temporary copy
        await file.close()
        if temp_file_path.exists():
            temp_file_path.unlink()
            logger.info(f"Temporary file '{temp_file_path.name}' deleted.")

# --- Existing Endpoints (No changes needed below) ---
@app.get("/list-files", response_model=FileList)
def list_files():
    """Lists all files in the department timetables directory."""
    if not DEPT_TIMETABLES_DIR.is_dir():
        raise HTTPException(status_code=500, detail="Results directory is missing.")
    
    files = [f.name for f in DEPT_TIMETABLES_DIR.iterdir() if f.is_file()]
    return {"files": files}

@app.get("/download/{file_name}")
def download_file(file_name: str):
    """Securely downloads a specific file by its name."""
    safe_filename = pathlib.Path(file_name).name
    file_path = DEPT_TIMETABLES_DIR / safe_filename
    
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail=f"File '{safe_filename}' not found.")
    
    return FileResponse(path=file_path, filename=safe_filename)