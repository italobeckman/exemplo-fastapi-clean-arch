# FastAPI - Vertical Slicing & Clean Architecture

Etemplate de referência paraconstrução de APIs **FastAPI**, **SQLAlchemy (Async)**, **Alembic** e **Docker**.

A arquitetura  **Clean Architecture** com  **Vertical Slicing**. 


---

## Conceitos Arquiteturais

### 1. Vertical Slicing 
Em arquiteturas tradicionais (como MVC em camadas horizontais), você agrupa arquivos pela sua função técnica (uma pasta para todos os *Controllers*, outra para todos os *Repositories*, etc.).

No **Vertical Slicing**, nós agrupamos o código pelo **Domínio de Negócio** ou **Feature**. Cada funcionalidade do sistema (ex: "Estados" ou "Municípios") é uma "Fatia" isolada. Se você precisar remover a funcionalidade de Municípios no futuro, basta excluir a pasta `app/modules/municipios/` sem medo de quebrar o resto do sistema.

### 2. Clean Architecture 
Dentro de cada "Fatia" (Módulo), aplicamos as regras da Clean Architecture. A regra é a **Regra da Dependência**: o código do núcleo (Domínio) não pode depender de nada das camadas externas (Banco de Dados, Framework Web, etc.). As dependências sempre apontam para dentro.

---

## Estrutura de Diretórios

A estrutura do projeto está dividida entre o núcleo compartilhado (`core`) e as fatias de funcionalidades (`modules`).

```text
app/
├── core/                        # Código compartilhado entre todas as fatias
│   ├── config.py                # Variáveis de ambiente
│   ├── database.py              # Conexão SQLAlchemy Async
│   ├── dependencies.py          # Injeção de Dependências (ex: get_db_session)
│   └── exceptions.py            # Tratador global de exceções HTTP
│
├── modules/                     # As "Fatias Verticais" (Vertical Slices)
│   ├── estados/                 # 🟩 FATIA: ESTADOS
│   │   ├── domain/              # Núcleo de negócio
│   │   ├── application/         # Casos de Uso e DTOs
│   │   ├── infrastructure/      # Banco de dados (Models e Repositories)
│   │   └── presentation/        # FastAPI (Rotas e Schemas)
│   │
│   └── municipios/              # 🟦 FATIA: MUNICÍPIOS
│       ├── domain/
│       ├── application/
│       ├── infrastructure/
│       └── presentation/
│
├── main.py                      # Ponto de entrada do FastAPI
└── router.py                    # Agregador central de rotas
```

---

## 🔍 Camadas (Dentro de um Módulo)

Cada módulo (ex: `estados`) possui 4 camadas distintas, isolando as responsabilidades:

### 1. `domain/` (Domínio)
O coração da sua aplicação. Representa a lógica pura do negócio.
- **`entities.py`**: Classes Python puras (`dataclasses`). **Não** conhecem o banco de dados e **não** herdam de modelos do SQLAlchemy.
- **`exceptions.py`**: Erros específicos de negócio (ex: `EstadoJaExisteError`).
- **Regra:** Zero importações de frameworks externos (nada de FastAPI, SQLAlchemy ou Pydantic).

### 2. `application/` (Aplicação)
Orquestra o fluxo de dados e dita **o que** o sistema faz.
- **`use_cases.py`**: Os Casos de Uso (ex: `CriarEstadoUseCase`). Eles chamam as validações do domínio e persistem os dados através das interfaces.
- **`interfaces.py`**: Classes Abstratas (`ABC`) ou Protocolos que definem contratos (ex: `IEstadoRepository`). O Caso de Uso depende dessa interface, não do banco de dados real. Isso é a **Inversão de Dependência**.
- **`dtos.py`**: Data Transfer Objects. Objetos burros usados apenas para trafegar dados entre as camadas sem vazar a Entidade de Domínio.

### 3. `infrastructure/` (Infraestrutura)
A camada que "suja as mãos". Fala com o mundo externo (Banco de Dados, APIs de terceiros).
- **`models.py`**: Os Modelos do ORM (SQLAlchemy). Definem a estrutura das tabelas no PostgreSQL.
- **`repositories.py`**: Implementa a interface criada na camada de Aplicação. Busca os dados no `EstadoModel` (banco) e os converte em `Estado` (Entidade pura do Domínio) para devolver ao Caso de Uso.

### 4. `presentation/` (Apresentação / Web)
A porta de entrada HTTP da sua aplicação.
- **`routes.py`**: Os *endpoints* do FastAPI (`@router.get`, `@router.post`).
- **`schemas.py`**: Modelos Pydantic. Validam os dados que chegam na requisição HTTP e formatam os dados que saem na resposta JSON.
- **Regra:** A rota apenas recebe o JSON, transforma num DTO, passa pro Caso de Uso, e devolve a resposta. Não deve conter regra de negócio!

---

## Tecnologias e Decisões de Design

*   **FastAPI & Uvicorn**: Framework web de alta performance.
*   **SQLAlchemy (Async) + asyncpg**: ORM moderno trabalhando 100% de forma assíncrona (não bloqueante) com o PostgreSQL.
*   **Alembic**: Ferramenta oficial do SQLAlchemy para **Migrações de Banco de Dados**. Toda mudança na estrutura de tabelas é versionada na pasta `/migrations`.
*   **Injeção de Dependência**: O FastAPI é utilizado para fabricar e injetar os Repositórios nos Casos de Uso através de `Depends()`, permitindo fácil "mockagem" nos testes de unidade.
*   **Tratamento de Exceções Desacoplado**: Exceções geradas no *Domínio* (ex: `NotFoundException`) borbulham até o FastAPI, onde um handler global (`core/exceptions.py`) converte magicamente isso num erro HTTP 404. O Domínio não precisa importar `HTTPException`.

---

## Como Executar o Projeto

Este projeto adota a arquitetura de **Microserviços para Migração** via Docker.

### Requisitos:
- Docker e Docker Compose (Docker Desktop rodando).

### Passo a passo:
1. Abra um terminal na raiz do projeto.
2. Execute o comando:
   ```bash
   docker-compose up -d --build
   ```
3. **O que acontece por trás dos panos?**
   - O contêiner `db` (PostgreSQL) é iniciado.
   - O contêiner `migrator` aguarda o banco ficar saudável, executa o comando `alembic upgrade head` para criar as tabelas e então encerra sua execução.
   - O contêiner `api` percebe que a migração terminou com sucesso e inicia o servidor Uvicorn.
4. Acesse a documentação Swagger da API no seu navegador:
   👉 **[http://localhost:8000/docs](http://localhost:8000/docs)**

---

## 🧪 Testes Unitários

O projeto utiliza **pytest** com **pytest-asyncio** para testes unitários dos Casos de Uso. Os testes usam `AsyncMock` para simular os repositórios, garantindo isolamento total do banco de dados.

### Estrutura de Testes

```text
tests/
├── __init__.py
├── test_estados_use_cases.py      # 14 testes (Criar, Listar, Obter, Atualizar, Deletar)
└── test_municipios_use_cases.py   # 16 testes (Criar, Listar, Obter, ListarPorEstado, Atualizar, Deletar)
```

### Executando os Testes

**Via Docker (recomendado):**
```bash
docker-compose run --rm --no-deps api python -m pytest tests/ -v
```
> A flag `--no-deps` impede que o banco de dados e o migrator sejam iniciados, já que os testes unitários não precisam deles.

**Localmente (com virtualenv):**
```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

### O que é testado?

| Módulo | Use Case | Cenários |
|--------|----------|----------|
| **Estados** | `CriarEstadoUseCase` | Sucesso, sigla duplicada, conversão para uppercase |
| | `ListarEstadosUseCase` | Lista com dados, lista vazia, paginação |
| | `ObterEstadoUseCase` | Estado existente, estado inexistente |
| | `AtualizarEstadoUseCase` | Sucesso, inexistente, sigla duplicada, manter mesma sigla |
| | `DeletarEstadoUseCase` | Sucesso, inexistente |
| **Municípios** | `CriarMunicipioUseCase` | Sucesso, estado inexistente |
| | `ListarMunicipiosUseCase` | Lista com dados, lista vazia, paginação |
| | `ObterMunicipioUseCase` | Município existente, inexistente |
| | `ListarMunicipiosPorEstadoUseCase` | Sucesso, estado inexistente, sem municípios |
| | `AtualizarMunicipioUseCase` | Sucesso, inexistente, estado inexistente, mudança de estado |
| | `DeletarMunicipioUseCase` | Sucesso, inexistente |
