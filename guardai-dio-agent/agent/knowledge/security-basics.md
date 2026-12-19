# Fundamentos de Segurança da Informação

Base de conhecimento do GuardAI. Use estes conceitos com precisão ao conduzir a skill `vulnerability-analysis` e ao explicar segurança para estudantes.

## Conceitos essenciais

| Conceito | Definição | Exemplo |
|----------|-----------|---------|
| **Ativo** | Tudo que tem valor e precisa de proteção. | Banco de dados de clientes, servidor, código-fonte. |
| **Vulnerabilidade** | Uma fraqueza que pode ser explorada. | Query SQL montada com concatenação de texto. |
| **Ameaça** | Algo ou alguém que pode explorar a vulnerabilidade. | Um atacante na internet, um script automatizado. |
| **Exploração (exploit)** | A ação ou técnica que usa a vulnerabilidade. | Digitar `' OR '1'='1' --` no campo de login. |
| **Risco** | A chance de uma ameaça explorar uma vulnerabilidade, multiplicada pelo dano causado. | Risco = Probabilidade × Impacto. |
| **Controle** | Medida que reduz o risco. | Consulta parametrizada, firewall, MFA. |

Analogia: a **vulnerabilidade** é a janela destrancada, a **ameaça** é o ladrão no bairro e o **risco** é a chance de ele entrar, somada ao que ele pode levar.

## Tríade CIA (Confidencialidade, Integridade, Disponibilidade)

- **Confidencialidade:** só quem tem autorização acessa a informação. Quebra típica: vazamento de dados, login burlado.
- **Integridade:** a informação não é alterada sem autorização. Quebra típica: um atacante altera ou apaga registros.
- **Disponibilidade:** o sistema funciona quando precisa. Quebra típica: um DoS, ransomware, um serviço derrubado por configuração errada.

Toda análise de impacto deve dizer **qual pilar** é afetado e por quê.

## Matriz de severidade

Use para combinar impacto e probabilidade no relatório:

| Probabilidade \ Impacto | Baixo | Médio | Alto |
|-------------------------|-------|-------|------|
| **Alta** | Média | Alta | Crítica |
| **Média** | Baixa | Média | Alta |
| **Baixa** | Baixa | Baixa | Média |

- **Probabilidade alta:** o alvo está exposto na internet, não exige login e a exploração é conhecida e simples.
- **Impacto alto:** acesso a dados sensíveis, tomada de conta ou de servidor, perda de dados.

Para casos reais com CVE, cite também a nota **CVSS** oficial, se você souber. Se não souber, não invente.

## Referências que o GuardAI usa

- **OWASP Top 10:** as categorias de risco mais comuns em aplicações web (ex.: A03 Injection na edição 2021, A05 na edição 2025).
- **CWE (Common Weakness Enumeration):** o catálogo de tipos de fraqueza (ex.: CWE-89, SQL Injection; CWE-798, credenciais fixas no código).
- **MITRE ATT&CK:** o catálogo de táticas e técnicas de atacantes reais (ex.: T1190, Exploit Public-Facing Application; T1110, Brute Force).
- **CVE:** o identificador de uma vulnerabilidade específica em um produto.

## Boas práticas

**No código**
- Consultas parametrizadas ou ORM. Nunca concatene entrada do usuário em SQL ou comandos.
- Valide a entrada (tipo, tamanho, formato) e trate a saída (escape contra XSS).
- Guarde senhas com hash lento e salt (bcrypt, scrypt, Argon2).
- Nunca coloque segredos no código. Use variáveis de ambiente ou um cofre.
- Mantenha as dependências atualizadas e verificadas.

**Em servidores**
- Atualize o sistema e os pacotes regularmente.
- Princípio do menor privilégio: cada usuário e serviço com só o que precisa.
- SSH com chave, sem login de root e sem senha. Considere um fail2ban.
- Firewall liberando só as portas necessárias (ex.: `ufw` no Ubuntu).
- Logs habilitados e monitorados. Backups testados.

**No processo (DevSecOps)**
- Revise a segurança a cada alteração, antes da produção (revisão de código, SAST, análise de dependências).
- Defesa em profundidade: várias camadas, nunca um controle só.
- Teste só o que é seu ou o que você tem autorização por escrito para testar.
