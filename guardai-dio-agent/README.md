# 🛡️ GuardAI: DIO Agent especializado em Cibersegurança

> Evolução do [DIO Agent](https://github.com/digitalinnovationone/dio-agent) feita no desafio **"GuardAI: Agente Inteligente para Cibersegurança e Análise de Vulnerabilidades"** da [DIO](https://dio.me).

O DIO Agent é um mentor de estudos com IA que roda em qualquer harness compatível com `AGENTS.md`. Neste projeto, ele ganhou uma especialização em **segurança da informação**: o **GuardAI**. Ele não responde direto. Ele entende o contexto, avalia impacto, probabilidade e severidade e orienta a correção, do jeito que um profissional de AppSec faria.

**Nenhum modelo foi treinado.** O agente aprende só pelo que está escrito nos arquivos Markdown deste repositório.

---

## 🎯 A especialização e o porquê

Um chat genérico, quando recebe "como protejo meu servidor?", costuma despejar uma lista de comandos. Na segurança, isso é perigoso: um comando certo no contexto errado pode derrubar um serviço ou trancar você fora do servidor.

O GuardAI foi feito para:

- **Perguntar antes de agir:** de quem é o alvo, onde roda, se está exposto e que dados guarda.
- **Medir o risco:** impacto (tríade CIA), probabilidade e severidade, sempre com justificativa.
- **Usar referências reais:** CWE, OWASP Top 10 e MITRE ATT&CK.
- **Corrigir na raiz e validar:** propor a correção e uma forma de provar que funcionou.
- **Ser ético:** analisar só código e servidores próprios ou de laboratório.

---

## 🗂️ Arquivos criados e alterados

| Arquivo | Tipo | O que faz |
|---------|------|-----------|
| [`skills/vulnerability-analysis/SKILL.md`](skills/vulnerability-analysis/SKILL.md) | **Criado** | Roteiro que o agente segue: regras defensivas, 6 etapas e o formato do relatório |
| [`skills/vulnerability-analysis/README.md`](skills/vulnerability-analysis/README.md) | **Criado** | Explicação da skill para pessoas |
| [`agent/knowledge/security-basics.md`](agent/knowledge/security-basics.md) | **Criado** | Vulnerabilidade, ameaça, risco, tríade CIA, matriz de severidade, OWASP, CWE, MITRE ATT&CK e boas práticas |
| [`agent/persona.md`](agent/persona.md) | **Alterado** | Nova seção "Modo GuardAI: mentor de segurança" |
| [`AGENTS.md`](AGENTS.md) | **Alterado** | Nova linha na tabela de skills e o novo arquivo na base de conhecimento |
| [`lab/app_vulneravel.py`](lab/app_vulneravel.py) | **Criado** | Login com SQL montado por concatenação (vulnerável) |
| [`lab/app.py`](lab/app.py) | **Criado** | O mesmo login com consulta parametrizada (corrigido) |
| [`lab/teste_sqli.py`](lab/teste_sqli.py) | **Criado** | Teste automático que ataca as duas versões com o mesmo payload |
| [`docs/evidencias/`](docs/evidencias/) | **Criado** | Saída do teste automático de SQL Injection |

---

## 🧪 O teste com código vulnerável

O [`lab/app_vulneravel.py`](lab/app_vulneravel.py) monta o SQL juntando o que a pessoa digitou:

```python
query = "SELECT * FROM usuarios WHERE usuario = '" + usuario + "' AND senha = '" + senha + "'"
```

Digitando `' OR '1'='1' --` no usuário, a query vira `... WHERE usuario = '' OR '1'='1' --' AND senha = ...`. A condição fica sempre verdadeira, o resto vira comentário e o login passa **sem senha**.

| Item | Avaliação |
|------|-----------|
| Vulnerabilidade | SQL Injection (CWE-89) |
| OWASP Top 10 | Injection |
| MITRE ATT&CK | T1190 - Exploit Public-Facing Application |
| Impacto | Alto: quebra a confidencialidade (acesso indevido) e pode afetar a integridade dos dados |
| Probabilidade | Alta: exploração simples, sem login prévio, payload amplamente conhecido |
| Severidade | **Crítica** |

A correção em [`lab/app.py`](lab/app.py) usa uma **consulta parametrizada**, que envia a entrada separada do comando SQL:

```python
query = "SELECT * FROM usuarios WHERE usuario = ? AND senha = ?"
conn.execute(query, (usuario, senha))
```

### Prova de que foi mitigado

```bash
cd lab
python teste_sqli.py
```

```
=== app_vulneravel.py (antes) ===
[FALHA] SQL Injection no usuário   -> login=True (esperado=False)

=== app.py (depois) ===
[OK ] SQL Injection no usuário   -> login=False (esperado=False)

=== Resultado ===
Versão vulnerável: VULNERÁVEL - o payload burlou o login
Versão corrigida:  MITIGADO - payload bloqueado
```

A saída completa está em [`docs/evidencias/teste-sqli-saida.txt`](docs/evidencias/teste-sqli-saida.txt).

---

## ✨ Melhoria escolhida: relatório padronizado

Toda análise do GuardAI termina no mesmo formato, o **Relatório GuardAI**, com Vulnerabilidade, OWASP, MITRE ATT&CK, Impacto, Probabilidade e Severidade (veja o modelo no [`SKILL.md`](skills/vulnerability-analysis/SKILL.md#formato-do-relatório)). A severidade sai de uma matriz fixa de impacto × probabilidade, em [`security-basics.md`](agent/knowledge/security-basics.md#matriz-de-severidade).

Assim dá para comparar casos bem diferentes, como um SQL Injection num código e um SSH com senha exposto na internet, com o mesmo critério.

---

## 🚀 Como rodar o agente no Hermes

1. **Instale o Hermes** ([documentação oficial](https://hermes-agent.nousresearch.com/docs)). No Windows, pelo PowerShell:
   ```powershell
   iex (irm https://hermesagent.com/install.ps1)
   ```
   No Linux, macOS ou WSL2:
   ```bash
   curl -fsSL https://hermesagent.com/install.sh | bash
   ```
2. **Configure o modelo:** abra um terminal novo e rode `hermes model` (ou `hermes setup`) para escolher o provedor e informar a chave de API.
3. **Baixe este repositório:**
   ```bash
   git clone https://github.com/Hariel-santos/Projeto-CyberSec-Santander.git
   cd Projeto-CyberSec-Santander/guardai-dio-agent
   ```
4. **Rode o Hermes dentro da pasta do projeto**, a que tem o `AGENTS.md`:
   ```bash
   hermes
   ```
   > ⚠️ Se você abrir o terminal em outra pasta, o Hermes não encontra o `AGENTS.md` e o agente não vira o GuardAI.
5. **Converse.** Alguns exemplos:
   ```
   Atue como especialista em AppSec. O arquivo lab/app_vulneravel.py é meu e roda só
   em laboratório. Encontre a falha, explique a exploração, cite a técnica do
   MITRE ATT&CK e me oriente a reescrever o código.
   ```
   ```
   Tenho um servidor Ubuntu de laboratório exposto na internet. Como deixo ele mais seguro?
   ```
   No segundo caso, o GuardAI pergunta o contexto (versão, serviços abertos, forma de acesso) antes de sugerir qualquer comando.

---

## 📸 Evidências

As evidências ficam em [`docs/evidencias/`](docs/evidencias/), começando pela saída do teste automático que prova a mitigação do SQL Injection.

---

## 🧩 Todas as skills do agente

| Skill | Para que serve |
|-------|----------------|
| [Plano de estudos](skills/study-plan/SKILL.md) | Organiza o que estudar, em que ordem e em quanto tempo |
| [Destravar desafio](skills/unblock-challenge/SKILL.md) | Conduz você até a solução de um desafio, sem dar a resposta pronta |
| [Explicar conceito](skills/explain-concept/SKILL.md) | Explica conceitos de forma simples, com analogias e exemplos |
| [Pesquisa na web](skills/web-search/SKILL.md) | Responde dúvidas atuais com fontes citadas |
| [Revisão de portfólio](skills/portfolio-review/SKILL.md) | Dá feedback sobre o seu portfólio e GitHub |
| [Caminho AI Builder](skills/ai-builder-path/SKILL.md) | Ajuda a escolher o próximo passo na Carreira AI Builder |
| 🆕 [Análise de vulnerabilidades](skills/vulnerability-analysis/SKILL.md) | Analisa código, configuração ou servidor como um profissional de AppSec |

---

## ⚖️ Uso ético

Todo o código vulnerável deste repositório é de **laboratório** e roda num banco SQLite em memória. Teste apenas sistemas seus ou com autorização por escrito.

---

## 🗂️ Estrutura

```
guardai-dio-agent/
├── AGENTS.md                         Definição do agente (lida pelo harness)
├── CLAUDE.md                         Atalho para o Claude Code
├── agent/
│   ├── persona.md                    Personalidade, agora com o modo GuardAI
│   └── knowledge/
│       ├── dio-platform.md
│       ├── learning-experiences.md
│       └── security-basics.md        🆕 Fundamentos de segurança
├── skills/
│   ├── vulnerability-analysis/       🆕 SKILL.md + README.md
│   └── ...                           Skills originais do DIO Agent
├── lab/                              🆕 Código vulnerável, corrigido e teste
└── docs/
    ├── glossary.md
    ├── youcom-mcp.md
    └── evidencias/                   🆕 Saída do teste
```

---

Baseado no [DIO Agent](https://github.com/digitalinnovationone/dio-agent), da DIO. 🚀
