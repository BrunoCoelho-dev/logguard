# LogGuard

Analisador de logs de autenticação (`auth.log`) do Linux, em Python.
Detecta tentativas de força bruta SSH e resume a atividade de login da máquina.

## O que ele faz

- Conta falhas de login SSH por IP e por usuário
- Alerta possível força bruta (3 ou mais falhas do mesmo IP)
- Lista logins aceitos e uso de `sudo`
- Salva relatório em texto (`relatorio.txt`) e JSON (`relatorio.json`)
- Trata arquivo inexistente com erro limpo, sem traceback

## Como usar

    python3 logguard.py exemplo.log
    sudo python3 logguard.py /var/log/auth.log

Sem argumento, ele analisa o `exemplo.log` incluído no repositório.

## Exemplo de saída

    Falhas por IP:
      185.220.1.10: 3
      45.90.2.77: 1

    Falhas por usuario:
      root: 2
      admin: 1
      bruno: 1

    Alertas de possivel forca bruta:
     ALERTA: 185.220.1.10 com 3 falhas

## Testes realizados

- Log de exemplo com ataques simulados
- `auth.log` real da minha máquina
- Arquivo vazio
- Arquivo inexistente

## Limites atuais

- Entende os padrões de falha SSH, login aceito e sudo do formato `auth.log`
- O limite de alerta é fixo em 3 falhas

Feito para estudo e defesa. Use apenas em sistemas próprios ou com autorização.
