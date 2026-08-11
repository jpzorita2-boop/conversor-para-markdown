# Conversor de Arquivos para Markdown

Aplicação web local (Flask) que usa a biblioteca `markitdown` para converter
qualquer arquivo suportado em `.md`, via upload/drag-and-drop no navegador.

## Como usar

1. **Instale as dependências** (uma única vez):

   ```bash
   pip install -r requirements.txt
   ```

2. **Rode a aplicação**:

   ```bash
   python app.py
   ```

3. **Abra o navegador** em:

   ```
   http://127.0.0.1:5000
   ```

4. Arraste um arquivo para a área indicada (ou clique para selecionar).
   Quando a conversão terminar, o arquivo `.md` é baixado automaticamente
   pelo navegador, com o mesmo nome do arquivo original.

## Observações

- Não é preciso alterar nada no código para converter arquivos diferentes —
  basta fazer o upload de outro arquivo pela interface.
- A aplicação aceita todos os formatos que o `MarkItDown` suporta (PDF, Word,
  PowerPoint, Excel, imagens, áudio, HTML, CSV, JSON, ZIP, etc.), já que o
  tipo de arquivo é detectado automaticamente pela própria biblioteca.
- Erros de conversão (arquivo corrompido, formato não suportado, etc.)
  aparecem na tela em vermelho, sem derrubar a aplicação.
- Para parar o servidor, use `Ctrl + C` no terminal.
- Por padrão o limite de upload é 200 MB; para mudar, edite a linha
  `app.config["MAX_CONTENT_LENGTH"]` em `app.py`.
