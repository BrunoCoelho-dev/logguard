import re
from collections import Counter
import sys
import json
from datetime import datetime
arquivo = sys.argv[1] if len(sys.argv) > 1 else "exemplo.log"
padrao_falha = re.compile(r"Failed password for (\S+) from (\S+)")
padrao_aceito = re.compile(r"Accepted password for (\S+) from (\S+)")
padrao_sudo = re.compile(r"sudo:\s+(\S+) : .*COMMAND=(.+)")
padrao_invalido = re.compile(r"Failed password for invalid user (\S+) from (\S+)")
falhas_por_ip = Counter()
falhas_por_usuario = Counter()
usuarios_invalidos = Counter()
horarios_por_ip = {}

try:
    f = open(arquivo)
except FileNotFoundError:
    print(f"Erro: arquivo nao encontrado: {arquivo}")
    sys.exit(1)

with f:        
    for linha in f:
        m = padrao_falha.search(linha)
        if m:
            usuario, ip = m.groups()
            falhas_por_ip[ip] += 1
            falhas_por_usuario[usuario] += 1
            horario = linha.split()[0]
            horarios_por_ip.setdefault(ip, []).append(horario)

        m2 = padrao_aceito.search(linha)
        if m2:
            print(f"Login aceito: usuario={m2.group(1)} ip={m2.group(2)}")

        m3 = padrao_sudo.search(linha)
        if m3:
            print(f"Sudo: usuario={m3.group(1)} comando={m3.group(2)}") 
        
        m4 = padrao_invalido.search(linha)
        if m4:
            usuarios_invalidos[m4.group(1)] += 1
            falhas_por_ip[m4.group(2)] += 1
            horarios_por_ip.setdefault(m4.group(2), []).append(linha.split()[0])

print("Falhas por IP:")
for ip, total in falhas_por_ip.most_common():
    print(f"  {ip}: {total}")

print("\nFalhas por usuario:")
for usuario, total in falhas_por_usuario.most_common():
    print(f"  {usuario}: {total}")
print("\nUsuarios invalidos tentados:")
for usuario, total in usuarios_invalidos.most_common():
    print(f"  {usuario}: {total}")
LIMITE = int(sys.argv[2]) if len(sys.argv) > 2 else 3
print("\nAlertas de possivel forca bruta:")
for ip, total in falhas_por_ip.items():
    if total >= LIMITE:
        tempos = [datetime.fromisoformat(h) for h in horarios_por_ip.get(ip, [])]
        if len(tempos) >= 2:
            janela = (max(tempos) - min(tempos)).total_seconds()
            print(f" ALERTA: {ip} com {total} falhas em {janela:.0f} segundos")
        else:
            print(f"ALERTA: {ip} com {total} falhas")

with open("relatorio.txt", "w") as r:
    r.write("Relatorio LogGuard\n")
    r.write(f"Arquivo analisado: {arquivo}\n\n")
    r.write("Falhas por IP:\n")
    for ip, total in falhas_por_ip.most_common():
        r.write(f"  {ip}: {total}\n")
    r.write("\nAlertas de possivel forca bruta:\n")
    for ip, total in falhas_por_ip.most_common():
        if total >= LIMITE:
            r.write(f"  ALERTA: {ip} com {total} falhas\n")

print("\nRelatorio salvo em relatorio.txt")     

dados = {
    "arquivo": arquivo,
    "falhas_por_ip": dict(falhas_por_ip),
    "falhas_por_usuario": dict(falhas_por_usuario),
    "usuarios_invalidos": dict(usuarios_invalidos),
    "alertas": [ip for ip, total in falhas_por_ip.items() if total >= LIMITE],

}

with open("relatorio.json", "w") as rj:
    json.dump(dados, rj, indent=2)

print("Relatorio JSON salvo em relatorio.json")    
