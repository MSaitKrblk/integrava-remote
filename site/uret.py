import sys,json,yaml
sur,mb,exe,src=sys.argv[1:5]
ind=lambda s,n:''.join((' '*n+l if l.strip() else '\n') for l in s.splitlines(True))
h=open('index.tpl.html').read().replace('@SURUM@',sur).replace('@MB@',mb).replace('@SHA@',exe); c=open('default.conf').read()
assert '@S' not in h and '@MB' not in h
b=f'https://github.com/MSaitKrblk/integrava-remote/releases/download/v{sur}/'
y=f'''services:
  indirme:
    image: nginx:alpine
    restart: unless-stopped
    command:
      - sh
      - -c
      - |
        set -e
        cd /data
        echo "{exe}  IntegravaRemote.exe" > /tmp/sum
        echo "{src}  kaynak.tar.gz" >> /tmp/sum
        if ! sha256sum -c /tmp/sum; then
          curl -fsSL --retry 5 -o yeni.exe {b}IntegravaRemote.exe
          curl -fsSL --retry 5 -o yeni.tar.gz {b}IntegravaRemote-1.5.5-kaynak.tar.gz
          mv yeni.exe IntegravaRemote.exe
          mv yeni.tar.gz kaynak.tar.gz
          sha256sum -c /tmp/sum
        fi
        exec nginx -g "daemon off;"
    volumes:
      - indirme-data:/data
      - type: bind
        source: ./index.html
        target: /usr/share/nginx/html/index.html
        content: |
{ind(h,10)}      - type: bind
        source: ./default.conf
        target: /etc/nginx/conf.d/default.conf
        content: |
{ind(c,10)}    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1/"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 120s
volumes:
  indirme-data:
'''
v=yaml.safe_load(y)['services']['indirme']['volumes']; assert v[1]['content']==h and v[2]['content']==c and '$' not in y
open('compose.yml','w').write(y); print(len(y))
