# Reverse proxy

PaperSync is meant to run behind a reverse proxy that terminates HTTPS. The container
itself doesn't publish a port; the proxy reaches it over an internal Docker network.

```text
Internet → Cloudflare Tunnel → Caddy → PaperSync (http://papersync:8000)
```

## Forwarded headers

PaperSync runs uvicorn with `--proxy-headers --forwarded-allow-ips "*"`, so it uses
`X-Forwarded-For` and `X-Forwarded-Proto` from the proxy. Because the container is only
reachable through the internal network, these headers can only come from your proxy.

!!! warning
    Don't publish port `8000` to the internet. With a published port, clients could send
    forged `X-Forwarded-*` headers directly.

## Caddy

```caddyfile
papersync.example.com {
    reverse_proxy papersync:8000
}
```

Caddy sets the forwarded headers itself. Behind Cloudflare Tunnel, point the tunnel's
public hostname at Caddy (or straight at `http://papersync:8000` if you don't use Caddy).

## nginx

```nginx
location / {
    proxy_pass http://papersync:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
}
```

## HTTPS and cookies

With `APP_ENV=production` (the default) the session cookie is only sent over HTTPS.
If login seems to succeed but you're sent straight back to the login page, the browser
is talking plain HTTP to PaperSync. Fix the proxy setup rather than switching to
`APP_ENV=development`.
