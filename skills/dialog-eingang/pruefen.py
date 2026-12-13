#!/usr/bin/env python3
"""Abnahme-Prüfskript für den Skill dialog-eingang.

Prüft eine lokal oder live laufende Instanz über echte HTTP-Anfragen auf
Erreichbarkeit, Admin-Abschottung, Open-Graph-Vorschau, Sicherheits-Header
und Cookie-Flags. Braucht nur Python 3 (Standardbibliothek), kein Konto.

Aufruf:
  python3 pruefen.py http://localhost:3125 --flow substack-weiter
  python3 pruefen.py https://dialog.beispiel.de --flow mein-flow --https-erzwingen
"""

from __future__ import annotations

import argparse
import http.client
import json
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field


@dataclass
class ResponseData:
    url: str
    status: int
    headers: dict[str, list[str]]
    body: str

    def header_values(self, name: str) -> list[str]:
        return self.headers.get(name.lower(), [])

    def first_header(self, name: str) -> str:
        values = self.header_values(name)
        return values[0] if values else ""


@dataclass
class AuditReport:
    base_url: str
    ok: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def fetch(url: str, timeout: float = 10.0) -> ResponseData:
    opener = urllib.request.build_opener(NoRedirectHandler())
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "dialog-eingang-pruefer/1.0",
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
        },
    )
    try:
        with opener.open(req, timeout=timeout) as resp:
            raw_headers = _collect_headers(resp.headers)
            body = resp.read().decode("utf-8", errors="replace")
            return ResponseData(url=url, status=resp.status, headers=raw_headers, body=body)
    except urllib.error.HTTPError as err:
        raw_headers = _collect_headers(err.headers)
        body = err.read().decode("utf-8", errors="replace") if err.fp else ""
        return ResponseData(url=url, status=err.code, headers=raw_headers, body=body)


def _collect_headers(message) -> dict[str, list[str]]:
    collected: dict[str, list[str]] = {}
    if message is None:
        return collected
    for key, val in message.items():
        collected.setdefault(key.lower(), []).append(val)
    return collected


def check_headers_and_cookies(resp: ResponseData, https_required: bool, report: AuditReport) -> None:
    csp = resp.first_header("content-security-policy")
    if not csp:
        report.errors.append("Content-Security-Policy-Header fehlt auf der Startseite.")
    else:
        csp_lower = csp.lower()
        if "frame-ancestors 'none'" not in csp_lower and "frame-ancestors 'self'" not in csp_lower:
            report.errors.append("CSP enthält kein frame-ancestors 'none' (Clickjacking-Schutz).")
        else:
            report.ok.append("CSP mit frame-ancestors vorhanden.")
        if "object-src 'none'" not in csp_lower:
            report.errors.append("CSP enthält kein object-src 'none'.")
        else:
            report.ok.append("CSP sperrt object-src.")

    nosniff = resp.first_header("x-content-type-options").lower()
    if nosniff == "nosniff":
        report.ok.append("X-Content-Type-Options: nosniff gesetzt.")
    else:
        report.errors.append("X-Content-Type-Options: nosniff fehlt.")

    if len(resp.header_values("x-content-type-options")) > 1:
        report.hints.append("X-Content-Type-Options wird doppelt gesendet (Proxy und App abgleichen).")

    if resp.first_header("cross-origin-opener-policy").lower() == "same-origin":
        report.ok.append("Cross-Origin-Opener-Policy: same-origin gesetzt.")
    else:
        report.hints.append("Cross-Origin-Opener-Policy: same-origin fehlt.")

    if resp.first_header("cross-origin-resource-policy").lower() == "same-origin":
        report.ok.append("Cross-Origin-Resource-Policy: same-origin gesetzt.")
    else:
        report.hints.append("Cross-Origin-Resource-Policy: same-origin fehlt.")

    if resp.first_header("permissions-policy"):
        report.ok.append("Permissions-Policy gesetzt.")
    else:
        report.hints.append("Permissions-Policy fehlt (Kamera und Ort abschalten, Mikrofon nur bei Bedarf).")

    server_hdr = resp.first_header("server")
    if server_hdr and re.search(r"/\d+\.\d+", server_hdr):
        report.hints.append(f"Server-Header verrät Versionsnummer ({server_hdr}); server_tokens off empfohlen.")

    if https_required:
        hsts = resp.first_header("strict-transport-security").lower()
        if "max-age=" in hsts:
            report.ok.append("Strict-Transport-Security (HSTS) aktiv.")
        else:
            report.errors.append("Strict-Transport-Security (HSTS) fehlt trotz HTTPS.")

    cookies = resp.header_values("set-cookie")
    if cookies:
        for raw_cookie in cookies:
            name = raw_cookie.split("=", 1)[0].strip()
            low = raw_cookie.lower()
            if "httponly" not in low:
                report.errors.append(f"Cookie '{name}' fehlt das HttpOnly-Flag.")
            if "samesite=" not in low:
                report.errors.append(f"Cookie '{name}' fehlt SameSite=Lax/Strict.")
            if https_required and "; secure" not in low:
                report.errors.append(f"Cookie '{name}' fehlt das Secure-Flag auf HTTPS.")
        if not any("Cookie '" in e for e in report.errors):
            report.ok.append(f"Cookie-Flags sauber ({len(cookies)} Cookie(s) geprüft).")


def run_audit(base_url: str, flow_slug: str | None, https_required: bool, admin_path: str) -> AuditReport:
    base = base_url.rstrip("/")
    parsed = urllib.parse.urlparse(base)
    if https_required and parsed.scheme != "https":
        report = AuditReport(base_url=base)
        report.errors.append(f"--https-erzwingen gesetzt, aber Adresse nutzt '{parsed.scheme}' statt 'https'.")
        return report

    report = AuditReport(base_url=base)

    # 1. Startseite
    try:
        root_resp = fetch(f"{base}/")
    except (urllib.error.URLError, ssl.SSLError, http.client.HTTPException, OSError) as exc:
        report.errors.append(f"Startseite {base}/ nicht erreichbar: {exc}")
        return report

    if root_resp.status == 200:
        report.ok.append("Startseite / antwortet mit HTTP 200.")
    else:
        report.errors.append(f"Startseite / antwortet mit HTTP {root_resp.status} statt 200.")

    if "<details" in root_resp.body.lower():
        report.ok.append("Aufklappbare Hinweise (<details>) auf der Startseite vorhanden.")
    else:
        report.hints.append("Kein <details>-Dropdown auf der Startseite gefunden (prüfen, ob Hinweise kompakt sind).")

    check_headers_and_cookies(root_resp, https_required, report)

    # 2. Direktlink-Flow (optional angegeben oder erster /f/<slug>-Link aus Startseite)
    slug = flow_slug
    if not slug:
        match = re.search(r'href="/f/([a-z0-9-]+)', root_resp.body)
        if match:
            slug = match.group(1)

    if slug:
        flow_url = f"{base}/f/{slug}?bezug=prueftest"
        flow_resp = fetch(flow_url)
        if flow_resp.status == 200:
            report.ok.append(f"Direktlink /f/{slug} antwortet mit HTTP 200.")
        else:
            report.errors.append(f"Direktlink /f/{slug} antwortet mit HTTP {flow_resp.status} statt 200.")

        if re.search(r'<meta[^>]+property=["\']og:title["\']', flow_resp.body, re.IGNORECASE):
            report.ok.append("Open-Graph-Vorschau (og:title) auf Direktlink vorhanden.")
        else:
            report.errors.append(f"og:title fehlt auf /f/{slug} (wichtig für Link-Vorschauen).")

        if "prueftest" in flow_resp.body:
            report.ok.append("URL-Parameter ?bezug= wird im Direktlink übernommen.")
        else:
            report.hints.append("URL-Parameter ?bezug= wurde im gerenderten Direktlink nicht angezeigt.")

        # Cookie-Check auch auf dem Flow (falls Session erst dort gesetzt wird)
        if flow_resp.header_values("set-cookie"):
            flow_cookies_before = len(report.errors)
            for raw_cookie in flow_resp.header_values("set-cookie"):
                name = raw_cookie.split("=", 1)[0].strip()
                low = raw_cookie.lower()
                if "httponly" not in low:
                    report.errors.append(f"Flow-Cookie '{name}' fehlt HttpOnly.")
                if https_required and "; secure" not in low:
                    report.errors.append(f"Flow-Cookie '{name}' fehlt Secure auf HTTPS.")
            if len(report.errors) == flow_cookies_before:
                report.ok.append("Flow-Cookies sauber (HttpOnly / Secure).")
    else:
        report.hints.append("Kein Flow-Slug gefunden oder übergeben (--flow <slug> zum Prüfen angeben).")

    # 3. Admin-Abschottung
    admin_clean = "/" + admin_path.lstrip("/")
    admin_resp = fetch(f"{base}{admin_clean}")
    if admin_resp.status in (301, 302, 303, 307, 401, 403):
        report.ok.append(f"Admin-Bereich {admin_clean} ist ohne Anmeldung gesperrt (HTTP {admin_resp.status}).")
    elif admin_resp.status == 200:
        report.errors.append(f"SICHERHEITSLÜCKE: {admin_clean} liefert ohne Anmeldung HTTP 200!")
    else:
        report.hints.append(f"{admin_clean} antwortet mit HTTP {admin_resp.status} (Pfad prüfen).")

    # 4. Öffentlicher Passwort-Reset abgeschaltet?
    pw_resp = fetch(f"{base}/passwords/new")
    if pw_resp.status in (404, 410):
        report.ok.append("Öffentliche Passwort-Reset-Route (/passwords/new) ist abgeschaltet (HTTP 404).")
    elif pw_resp.status == 200:
        report.errors.append("Öffentliche Route /passwords/new antwortet mit HTTP 200 (unnötige Mail-Trigger-Fläche).")

    # 5. Healthcheck /up
    up_resp = fetch(f"{base}/up")
    if up_resp.status == 200:
        report.ok.append("Healthcheck /up antwortet mit HTTP 200.")
    else:
        report.hints.append(f"Healthcheck /up antwortet mit HTTP {up_resp.status} (hilfreich für Wachhund-Überwachung).")

    return report


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(
        description="Prüft eine laufende dialog-eingang-App auf Erreichbarkeit, Schutzheader und Admin-Abschottung."
    )
    parser.add_argument("url", help="Basis-URL der App, z. B. http://localhost:3125 oder https://dialog.beispiel.de")
    parser.add_argument("--flow", dest="flow_slug", default=None, help="Slug eines aktiven Flows für den Direktlink-Test")
    parser.add_argument("--admin-pfad", default="/admin", help="Pfad zum geschützten Admin-Bereich (Standard: /admin)")
    parser.add_argument("--https-erzwingen", action="store_true", help="Prüft zusätzlich HSTS und Secure-Cookie-Flags")
    parser.add_argument("--json", action="store_true", help="Ausgabe als JSON für Skripte und Agenten")
    args = parser.parse_args(argv)

    https_required = args.https_erzwingen or args.url.lower().startswith("https://")
    report = run_audit(args.url, args.flow_slug, https_required, args.admin_pfad)

    if args.json:
        print(
            json.dumps(
                {
                    "url": report.base_url,
                    "bestanden": len(report.errors) == 0,
                    "ok": report.ok,
                    "fehler": report.errors,
                    "hinweise": report.hints,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"Prüfung: {report.base_url}")
        print(f"OK ({len(report.ok)}):")
        for item in report.ok:
            print(f"  [OK]      {item}")
        if report.hints:
            print(f"\nHinweise ({len(report.hints)}):")
            for item in report.hints:
                print(f"  [HINWEIS] {item}")
        if report.errors:
            print(f"\nFehler ({len(report.errors)}):")
            for item in report.errors:
                print(f"  [FEHLER]  {item}")
        print(f"\nErgebnis: {'BESTANDEN' if not report.errors else 'NICHT BESTANDEN'}")

    return 0 if not report.errors else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
