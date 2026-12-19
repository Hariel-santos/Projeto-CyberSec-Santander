# Força bruta na prática com Medusa e Kali Linux

Esse repositório é o meu registro do desafio de força bruta do Bootcamp de Cibersegurança da DIO. A ideia foi montar um laboratório do zero, atacar alguns serviços vulneráveis de propósito e anotar o que funcionou, o que deu errado e como dá pra se defender de cada coisa.

Deixo claro desde já: tudo isso foi feito numa rede isolada, só entre as minhas próprias máquinas virtuais. Rodar esse tipo de ataque em sistema que não é seu, sem autorização, é crime (Lei 12.737/2012). O laboratório existe justamente pra aprender sem fazer besteira.

## Como montei o laboratório

Usei duas máquinas no VirtualBox: o Kali Linux como atacante e o Metasploitable 2 como alvo. As duas ficaram numa rede host-only, então nada disso toca a internet. O Metasploitable já vem com um monte de serviço mal configurado e a senha padrão `msfadmin` / `msfadmin`, que é o que faz ele ser perfeito pra treino.

![As duas VMs rodando](images/01-ambiente-vms.png)

A primeira coisa foi descobrir o IP do alvo. Rodei `ip a` dentro do Metasploitable e peguei o endereço na interface eth0, que no meu caso ficou `192.168.56.101`.

![IP do alvo](images/02-ip-alvo.png)

## Vendo o que estava aberto (Nmap)

Antes de sair atacando, quis saber quais serviços estavam de pé. Pra isso usei o Nmap:

```bash
nmap -sV -p 21,22,80,139,445 192.168.56.101
```

O `-sV` é o que importa aqui: ele não só diz que a porta está aberta, mas tenta descobrir a versão do serviço. Descobri FTP (vsftpd 2.3.4), SSH, um Apache na 80 e o Samba nas portas 139 e 445 — ou seja, FTP, Web e SMB pra brincar.

![Resultado do Nmap](images/03-nmap.png)

## As wordlists

Montei duas listas pequenas, uma de usuários e outra de senhas. Num ataque de verdade a pessoa usaria algo gigante tipo a rockyou.txt, mas pro laboratório eu quis listas curtas só pra mostrar a ideia e o ataque terminar rápido.

Na primeira tentativa tentei criar os arquivos com `printf` colando direto no terminal e deu ruim — o terminal meteu uns caracteres estranhos por causa da colagem. Acabei criando tudo no nano, que resolveu. Ficaram assim:

```
users.txt -> msfadmin, admin, root, user, service
senhas.txt -> 123456, password, msfadmin, admin, root, senha123
```

![Conteúdo das wordlists](images/04-wordlists.png)

## Ataque 1: FTP

Esse foi o mais direto. Joguei o Medusa contra a porta 21 testando cada usuário com cada senha:

```bash
medusa -h 192.168.56.101 -U users.txt -P senhas.txt -M ftp
```

O `-U` e o `-P` apontam as listas, o `-M ftp` diz qual serviço atacar. Em poucos segundos ele achou `msfadmin` / `msfadmin` e marcou como SUCCESS.

![Força bruta no FTP com Medusa](images/05-ftp-medusa.png)

## Ataque 2: SMB com password spraying

No SMB resolvi fazer diferente. Em vez de testar mil senhas num usuário só (que num ambiente real bloquearia a conta rápido), fiz o contrário: peguei uma senha comum e testei ela em vários usuários. Isso é o chamado password spraying.

Mas antes precisava saber quais usuários existiam. Rodei o enum4linux pra enumerar:

```bash
enum4linux -U 192.168.56.101
```

Ele cuspiu a lista de usuários do sistema (msfadmin, root, ftp, postgres e vários outros).

![Enumeração com enum4linux](images/06-smb-enum4linux.png)

Com os usuários em mãos, mandei o Medusa com uma senha só (repare no `-p` minúsculo, que é senha única):

```bash
medusa -h 192.168.56.101 -U users.txt -p "msfadmin" -M smbnt
```

Deu certo de novo no msfadmin, e ainda mostrou que a conta tinha acesso de administrador no compartilhamento (ADMIN$).

![Password spraying no SMB](images/07-smb-medusa.png)

## Ataque 3: formulário web do DVWA

Esse foi o que mais me deu trabalho. Atacar um formulário de login é mais chato porque não basta mandar usuário e senha — precisa dizer ao programa quais são os campos do formulário, passar o cookie da sessão logada e avisar qual texto aparece quando o login falha. Aqui troquei o Medusa pelo Hydra, que lida melhor com formulário HTTP (o desafio deixa a gente adaptar as ferramentas).

Primeiro loguei no DVWA com `admin` / `password` e baixei a segurança pra Low, que é o nível mais fácil de atacar.

![DVWA em segurança Low](images/08-dvwa-security.png)

Depois peguei o PHPSESSID no F12 do navegador (aba de cookies) e montei o comando. A versão que funcionou pra mim foi essa:

```bash
hydra 192.168.56.101 http-get-form "/dvwa/vulnerabilities/brute/:username=^USER^&password=^PASS^&Login=Login:H=Cookie\: PHPSESSID=SEU_PHPSESSID; security=low:Username and/or password incorrect" -l admin -P senhas.txt
```

O `^USER^` e `^PASS^` são onde o Hydra encaixa os valores das listas, o `H=Cookie` carrega a sessão e o final é a frase que o DVWA mostra quando erra a senha. Ele achou `admin` / `password`.

![Hydra achando a senha do DVWA](images/09-dvwa-hydra-sucesso.png)

### O perrengue do Hydra

Esse comando não saiu de primeira, e acho importante registrar porque foi onde mais aprendi. No começo o Hydra ficava reclamando `no valid optional parameter type given: F`, não importava se eu usava `F=incorrect` ou `S=`. Fiquei um tempo testando até perceber duas coisas: essa versão não engolia o `F=` na frente da condição, e o cookie com os dois-pontos tava bagunçando a leitura dos campos. Resolvi colocando o cookie antes da condição de falha e passando a frase de erro como texto puro, sem prefixo. Aí foi.

![Erros do Hydra até acertar](images/10-troubleshooting-hydra.png)

## O que dá pra fazer pra se defender

Depois de ver como foi fácil quebrar isso tudo, a parte das defesas ficou óbvia. O que mais protege contra força bruta é senha forte somada a bloqueio da conta depois de algumas tentativas erradas — só isso já derruba a maioria desses ataques.

No FTP, o ideal é nem usar FTP puro e sim SFTP ou FTPS, além de cortar o login anônimo. No formulário web, coisas como CAPTCHA, limite de tentativas por tempo e autenticação em dois fatores acabam com o ataque automatizado. No SMB, desligar o SMBv1 antigo, exigir senhas longas e segmentar a rede ajuda bastante. E em qualquer um dos casos vale ter um monitoramento olhando picos de falha de login e uma ferramenta tipo Fail2ban banindo IP que insiste demais.

## Conclusão

No fim o laboratório deixou claro que a combinação de serviço mal configurado com senha fraca é o que abre a porta, seja no FTP, no SMB ou no login web. Cada vetor tem suas ferramentas, mas a defesa quase sempre volta pros mesmos dois pontos: senha boa e limite de tentativa. E o perrengue com o Hydra me ensinou que entender a sintaxe da ferramenta é tão importante quanto entender o ataque em si.

---

Ferramentas usadas: Kali Linux, Nmap, Medusa, Hydra e enum4linux. Alvo: Metasploitable 2 com DVWA.
