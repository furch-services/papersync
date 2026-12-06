# Reverse Proxy

PaperSync ist für den Betrieb hinter einem Reverse Proxy gedacht, der HTTPS terminiert. Der
Container selbst gibt keinen Port frei; der Proxy erreicht ihn über ein internes Docker-Netzwerk.

```text
Internet → Cloudflare Tunnel → Caddy → PaperSync (http://papersync:8000)
```

## Weitergeleitete Header

PaperSync startet uvicorn mit `--proxy-headers --forwarded-allow-ips "*"` und übernimmt damit
`X-Forwarded-For` und `X-Forwarded-Proto` vom Proxy. Da der Container nur über das interne
Netzwerk erreichbar ist, können diese Header nur von Ihrem Proxy kommen.

!!! warning
    Geben Sie Port `8000` nicht ins Internet frei. Mit freigegebenem Port könnten Clients
    gefälschte `X-Forwarded-*`-Header direkt senden.

## Caddy

```caddyfile
papersync.example.com {
    reverse_proxy papersync:8000
}
```

Caddy setzt die weitergeleiteten Header selbst. Hinter einem Cloudflare Tunnel richten Sie den
öffentlichen Hostnamen des Tunnels auf Caddy (oder direkt auf `http://papersync:8000`, wenn Sie
kein Caddy nutzen).

## nginx

```nginx
location / {
    proxy_pass http://papersync:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

## HTTPS und Cookies

Mit `APP_ENV=production` (Standard) wird das Sitzungs-Cookie nur über HTTPS gesendet. Wenn die
Anmeldung scheinbar klappt, Sie aber sofort wieder auf der Anmeldeseite landen, spricht der
Browser reines HTTP mit PaperSync. Korrigieren Sie dann die Proxy-Einrichtung, statt auf
`APP_ENV=development` umzustellen.
