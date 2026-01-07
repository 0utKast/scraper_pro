from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
import shutil
import asyncio
import sys
from scraper import Scraper

# Fix for Windows asyncio loop with subprocesses (required for Playwright)
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

app = FastAPI(title="Web Scraper Pro API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OUTPUT_DIR = os.path.join(os.getcwd(), "output")
scraper = Scraper(output_dir=OUTPUT_DIR)

class ScrapeRequest(BaseModel):
    url: str
    max_depth: Optional[int] = 0
    save_pdf: Optional[bool] = True

class ScrapeResult(BaseModel):
    url: str
    html_file: Optional[str] = None
    pdf_file: Optional[str] = None
    success: bool
    error: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Web Scraper API is running"}

@app.post("/scrape", response_model=List[ScrapeResult])
async def start_scraping(request: ScrapeRequest):
    if not request.url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid URL. Must start with http:// or https://")
    
    try:
        if request.max_depth == 0:
            # Single page
            result = await scraper.scrape_url(request.url, request.save_pdf)
            return [result]
        else:
            # Recursive crawl
            results = await scraper.crawl(request.url, request.max_depth, request.save_pdf)
            return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/files/{filename}")
async def get_file(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(file_path):
        from fastapi.responses import FileResponse
        return FileResponse(file_path)
    raise HTTPException(status_code=404, detail="File not found")

if __name__ == "__main__":
    import uvicorn
    # En Windows, reload=True usa spawn y puede perder la politica del loop.
    # Usamos factory o simplemente lo ejecutamos sin reload para estabilidad máxima.
    uvicorn.run(app, host="0.0.0.0", port=8080)
