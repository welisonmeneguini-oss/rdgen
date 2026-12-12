#!/usr/bin/env bash
# TianBa Suporte · publicação automática do instalador
# Roda UMA vez no servidor tianba-suporte (como root). Depois disso, toda versão
# nova que o gerador (rdgen) salvar vira o arquivo do link de download, sozinha.
#   - acha o arquivo publicado hoje (TianBa-Suporte.exe, o do link /baixar/)
#   - acha a pasta onde o gerador salva os .exe (exe/<uuid>/...)
#   - instala /usr/local/bin/tianba-suporte-sync e um cron a cada 5 minutos
# Nada é apagado: a versão anterior fica guardada como .anterior.exe.
set -euo pipefail

echo "== TianBa Suporte · instalando a publicação automática =="

ALVO=$(find / -xdev -name 'TianBa-Suporte.exe' -type f -not -path '*/exe/*' -not -path '/proc/*' 2>/dev/null | head -1 || true)
if [ -z "$ALVO" ]; then
  echo "ERRO: não achei o TianBa-Suporte.exe publicado (link /baixar/). Mande um print desta tela para o Claude."
  exit 1
fi

ORIGEM=$(find / -xdev -type d -name exe -not -path '/proc/*' 2>/dev/null | while read -r d; do
  if ls "$d"/*/*.exe >/dev/null 2>&1; then echo "$d"; fi
done | head -1 || true)
if [ -z "$ORIGEM" ]; then
  echo "ERRO: não achei a pasta exe/ do gerador com instaladores. Mande um print desta tela para o Claude."
  exit 1
fi

echo "Arquivo publicado : $ALVO"
echo "Pasta do gerador  : $ORIGEM"

cat > /usr/local/bin/tianba-suporte-sync <<EOF
#!/usr/bin/env bash
# Copia o instalador .exe mais novo do gerador para o link de download.
set -eu
ALVO="$ALVO"
ORIGEM="$ORIGEM"
NOVO=\$(ls -t "\$ORIGEM"/*/*.exe 2>/dev/null | head -1 || true)
[ -n "\$NOVO" ] || exit 0
[ "\$NOVO" -nt "\$ALVO" ] || exit 0
TAM=\$(stat -c %s "\$NOVO")
[ "\$TAM" -gt 10000000 ] || { echo "\$(date -Is) ignorado (pequeno demais): \$NOVO" >> /var/log/tianba-suporte-sync.log; exit 0; }
# espera o arquivo parar de crescer (upload terminando)
sleep 20; [ "\$(stat -c %s "\$NOVO")" = "\$TAM" ] || exit 0
cp -p "\$ALVO" "\${ALVO%.exe}.anterior.exe"
cp "\$NOVO" "\$ALVO.tmp" && mv "\$ALVO.tmp" "\$ALVO"
touch "\$ALVO"
echo "\$(date -Is) publicado: \$NOVO -> \$ALVO" >> /var/log/tianba-suporte-sync.log
EOF
chmod 755 /usr/local/bin/tianba-suporte-sync

{ crontab -l 2>/dev/null || true; } | { grep -v tianba-suporte-sync || true; } > /tmp/tianba-cron
echo '*/5 * * * * /usr/local/bin/tianba-suporte-sync' >> /tmp/tianba-cron
crontab /tmp/tianba-cron && rm -f /tmp/tianba-cron

/usr/local/bin/tianba-suporte-sync || true
echo
echo "PRONTO. Publicação automática ligada (confere a cada 5 minutos)."
echo "Histórico: /var/log/tianba-suporte-sync.log"
tail -3 /var/log/tianba-suporte-sync.log 2>/dev/null || true
echo; echo "Agendado:"; crontab -l
echo; echo "Link de download:"; ls -la "$(dirname "$ALVO")"
echo; echo "Instaladores no gerador:"; ls -lt "$ORIGEM"/*/*.exe | head -5
