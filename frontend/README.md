# Monitor de preços

O frontend cadastra e lista monitoramentos através da API FastAPI. O backend é
quem grava os dados no SQLite; o navegador não acessa o arquivo do banco.

## Executar localmente

Em um terminal, inicie o backend:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Em outro terminal, a partir da raiz do repositório, inicie o frontend:

```bash
npm install --prefix frontend
npm run dev
```

Se preferir, entre em `frontend/` e rode `npm run dev`. Abra o endereço
mostrado pelo Vite. Durante o desenvolvimento, as chamadas
`/api` do frontend são encaminhadas para o backend em `http://127.0.0.1:8000`.
O banco `backend/database.db` é criado automaticamente. Para escolher outro
arquivo, defina `DATABASE_PATH` antes de iniciar o backend.

Se o Vite disser que já existe outro processo na porta 5173, o servidor já está
rodando: abra o endereço local mostrado anteriormente, em vez de iniciar uma
segunda cópia.

## Etapa atual

É possível criar e listar rotas com origem, destino, data e preço máximo em
reais. A integração com a Travelpayouts e as consultas automáticas ainda não
estão implementadas. A documentação interativa da API fica em
`http://127.0.0.1:8000/docs`.
