import io
import os
import shutil
import tempfile
import traceback
from pathlib import Path

from flask import Flask, request, jsonify, send_file
from markitdown import MarkItDown

app = Flask(__name__)

# Tamanho máximo de upload: 200 MB (ajuste se precisar)
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024

INDEX_HTML = """<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Conversor para Markdown</title>
<style>
  :root {
    --azul: #2563eb;
    --azul-escuro: #1d4ed8;
    --verde: #16a34a;
    --vermelho: #dc2626;
    --cinza: #6b7280;
    --fundo: #f8fafc;
  }
  * { box-sizing: border-box; }
  body {
    font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: var(--fundo);
    margin: 0;
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 24px;
  }
  .card {
    background: #fff;
    border-radius: 16px;
    box-shadow: 0 4px 24px rgba(0,0,0,0.08);
    padding: 40px;
    width: 100%;
    max-width: 560px;
    text-align: center;
  }
  h1 {
    font-size: 1.4rem;
    margin: 0 0 6px;
    color: #111827;
  }
  p.subtitle {
    color: var(--cinza);
    margin: 0 0 28px;
    font-size: 0.95rem;
  }
  #dropzone {
    border: 2px dashed #cbd5e1;
    border-radius: 12px;
    padding: 48px 20px;
    cursor: pointer;
    transition: border-color 0.15s, background 0.15s;
  }
  #dropzone.dragover {
    border-color: var(--azul);
    background: #eff6ff;
  }
  #dropzone svg { width: 42px; height: 42px; color: var(--azul); margin-bottom: 12px; }
  #dropzone p { margin: 4px 0; color: #374151; }
  #dropzone p.small { color: var(--cinza); font-size: 0.85rem; }
  input[type=file] { display: none; }
  #status {
    margin-top: 20px;
    min-height: 24px;
    font-size: 0.95rem;
    font-weight: 500;
  }
  #status.info { color: var(--azul); }
  #status.success { color: var(--verde); }
  #status.error { color: var(--vermelho); white-space: pre-wrap; }
  .spinner {
    display: inline-block;
    width: 16px; height: 16px;
    border: 2px solid #cbd5e1;
    border-top-color: var(--azul);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    vertical-align: middle;
    margin-right: 8px;
  }
  @keyframes spin { to { transform: rotate(360deg); } }
</style>
</head>
<body>
  <div class="card">
    <h1>Conversor de Arquivos para Markdown</h1>
    <p class="subtitle">Faça upload do arquivo desejado (PDF, Word, PowerPoint, Excel, imagens, áudio, HTML e outros)</p>

    <div id="dropzone">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="1.5">
        <path stroke-linecap="round" stroke-linejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5M16.5 12L12 16.5m0 0L7.5 12m4.5 4.5V3" />
      </svg>
      <p><strong>Arraste um arquivo aqui</strong> ou clique para selecionar</p>
      <p class="small">O arquivo convertido (.md) será baixado automaticamente</p>
    </div>
    <input type="file" id="fileInput">

    <div id="status"></div>
  </div>

<script>
  const dropzone = document.getElementById("dropzone");
  const fileInput = document.getElementById("fileInput");
  const statusEl = document.getElementById("status");

  dropzone.addEventListener("click", () => fileInput.click());

  ["dragenter", "dragover"].forEach(evt =>
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.add("dragover");
    })
  );

  ["dragleave", "drop"].forEach(evt =>
    dropzone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
    })
  );

  dropzone.addEventListener("drop", (e) => {
    const files = e.dataTransfer.files;
    if (files.length > 0) handleFile(files[0]);
  });

  fileInput.addEventListener("change", () => {
    if (fileInput.files.length > 0) handleFile(fileInput.files[0]);
  });

  function setStatus(message, type) {
    statusEl.className = type;
    statusEl.innerHTML = message;
  }

  async function handleFile(file) {
    setStatus('<span class="spinner"></span>Convertendo "' + file.name + '"...', "info");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("/convert", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        let msg = "Erro ao converter o arquivo.";
        try {
          const data = await response.json();
          if (data.error) msg = data.error;
        } catch (_) {}
        setStatus("❌ " + msg, "error");
        return;
      }

      const blob = await response.blob();
      const outputName = file.name.replace(/\\.[^.]+$/, "") + ".md";

      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = outputName;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);

      setStatus("✅ Conversão concluída! Download de \\"" + outputName + "\\" iniciado.", "success");
    } catch (err) {
      setStatus("❌ Erro de conexão com o servidor: " + err.message, "error");
    }

    fileInput.value = "";
  }
</script>
</body>
</html>
"""


@app.route("/")
def index():
    return INDEX_HTML


@app.route("/convert", methods=["POST"])
def convert():
    if "file" not in request.files:
        return jsonify({"error": "Nenhum arquivo foi enviado."}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Nenhum arquivo foi selecionado."}), 400

    # Mantém o nome original (com acentos/espaços), só remove separadores de path
    original_name = os.path.basename(file.filename)
    original_name = original_name.replace("\\", "_").replace("/", "_")

    work_dir = tempfile.mkdtemp(prefix="md_convert_")
    try:
        input_path = os.path.join(work_dir, original_name)
        file.save(input_path)

        md = MarkItDown(enable_plugins=True)
        result = md.convert(input_path)

        output_name = Path(original_name).stem + ".md"
        md_bytes = result.text_content.encode("utf-8")

        return send_file(
            io.BytesIO(md_bytes),
            as_attachment=True,
            download_name=output_name,
            mimetype="text/markdown",
        )
    except Exception as e:
        traceback.print_exc()
        return jsonify({"error": f"Falha ao converter o arquivo: {e}"}), 500
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    # PORT é definida automaticamente por serviços de hospedagem (Render, Railway, etc.)
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
