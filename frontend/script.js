const API_BASE = 'http://localhost:8080';

document.getElementById('start-btn').addEventListener('click', async () => {
    const url = document.getElementById('url-input').value;
    const maxDepth = parseInt(document.getElementById('depth-input').value);
    const savePdf = document.getElementById('pdf-toggle').checked;

    const btn = document.getElementById('start-btn');
    const loader = document.getElementById('loader');
    const btnText = document.getElementById('btn-text');
    const errorMsg = document.getElementById('error-msg');
    const resultsSection = document.getElementById('results-section');
    const resultsList = document.getElementById('results-list');

    if (!url) {
        showError("Por favor, introduce una URL válida");
        return;
    }

    // UI Feedback
    btn.disabled = true;
    loader.style.display = 'block';
    btnText.innerText = 'Scrapeando...';
    errorMsg.style.display = 'none';
    resultsList.innerHTML = '';

    try {
        const response = await fetch(`${API_BASE}/scrape`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                url: url,
                max_depth: maxDepth,
                save_pdf: savePdf
            })
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Error desconocido en el servidor");
        }

        const results = await response.json();
        renderResults(results);
        resultsSection.style.display = 'block';

    } catch (err) {
        showError(err.message);
    } finally {
        btn.disabled = false;
        loader.style.display = 'none';
        btnText.innerText = 'Iniciar Scraping';
    }
});

function showError(msg) {
    const errorMsg = document.getElementById('error-msg');
    errorMsg.innerText = `❌ Error: ${msg}`;
    errorMsg.style.display = 'block';
}

function renderResults(results) {
    const resultsList = document.getElementById('results-list');

    results.forEach(res => {
        const item = document.createElement('div');
        item.className = 'result-item';

        const info = document.createElement('div');
        info.className = 'result-info';
        info.innerHTML = `
            <h4>${new URL(res.url).pathname || '/'}</h4>
            <p>${res.url}</p>
        `;

        const actions = document.createElement('div');
        actions.className = 'result-actions';

        if (res.success) {
            // HTML Download
            const htmlName = res.html_file.split('\\').pop().split('/').pop();
            actions.innerHTML += `
                <a href="${API_BASE}/files/${htmlName}" target="_blank" class="btn-icon">
                    📄 HTML
                </a>
            `;

            // PDF Download
            if (res.pdf_file) {
                const pdfName = res.pdf_file.split('\\').pop().split('/').pop();
                actions.innerHTML += `
                    <a href="${API_BASE}/files/${pdfName}" target="_blank" class="btn-icon">
                        📕 PDF
                    </a>
                `;
            }
        } else {
            actions.innerHTML = `<span style="color: #ef4444; font-size: 0.8rem;">Fallo</span>`;
        }

        item.appendChild(info);
        item.appendChild(actions);
        resultsList.appendChild(item);
    });
}
