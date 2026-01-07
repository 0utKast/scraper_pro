import asyncio
from playwright.async_api import async_playwright
import os
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import uuid

class Scraper:
    def __init__(self, output_dir="output"):
        self.output_dir = output_dir
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    async def scrape_url(self, url: str, save_pdf: bool = True):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            try:
                print(f"Scraping: {url}")
                await page.goto(url, wait_until="networkidle", timeout=60000)
                
                content = await page.content()
                
                filename = str(uuid.uuid4())
                html_path = os.path.join(self.output_dir, f"{filename}.html")
                pdf_path = None
                
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(content)
                
                if save_pdf:
                    pdf_path = os.path.join(self.output_dir, f"{filename}.pdf")
                    await page.pdf(path=pdf_path, format="A4", print_background=True)
                
                await browser.close()
                return {
                    "url": url,
                    "html_file": html_path,
                    "pdf_file": pdf_path,
                    "success": True
                }
            except Exception as e:
                await browser.close()
                return {"url": url, "error": str(e), "success": False}

    async def crawl(self, base_url: str, max_depth: int = 1, save_pdf: bool = True):
        visited = set()
        to_visit = [(base_url, 0)]
        results = []
        domain = urlparse(base_url).netloc

        while to_visit:
            current_url, depth = to_visit.pop(0)
            
            if current_url in visited or depth > max_depth:
                continue
            
            visited.add(current_url)
            res = await self.scrape_url(current_url, save_pdf)
            results.append(res)
            
            if depth < max_depth and res.get("success"):
                # Extract links for next depth
                with open(res["html_file"], "r", encoding="utf-8") as f:
                    soup = BeautifulSoup(f.read(), "html.parser")
                    for a in soup.find_all("a", href=True):
                        link = urljoin(current_url, a["href"])
                        # Only stay within the same domain
                        if urlparse(link).netloc == domain and link not in visited:
                            to_visit.append((link, depth + 1))
                            
        return results
