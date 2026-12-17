from __future__ import annotations

import subprocess
import sys
from pathlib import Path


PLATFORMS = {
    "Instagram": "https://www.instagram.com/p/aye83DjauH/",
    "TikTok": "https://www.tiktok.com/@leenabhushan/video/6748451240264420610",
    "YouTube": "https://www.youtube.com/watch?v=YE7VzlLtp-4",
    "Facebook": "https://www.facebook.com/video.php?v=274175099429670",
    "X/Twitter": "https://twitter.com/MunTheShinobi/status/1600009574919962625",
    "Reddit": "https://www.reddit.com/r/videos/comments/6rrwyj/that_small_heart_attack/",
    "Vimeo": "https://player.vimeo.com/video/54469442",
    "Dailymotion": "https://www.dailymotion.com/video/x5kesuj",
    "Pinterest": "https://www.pinterest.com/pin/664281013778109217/",
    "Bluesky": "https://bsky.app/profile/bsky.app/post/3l3vgf77uco2g",
    "Twitch": "https://www.twitch.tv/videos/1536751224",
}
REPORT_PATH = Path("platform-health-report.md")


def check_platform(name: str, url: str) -> tuple[bool, str, str]:
    command = [
        sys.executable,
        "-m",
        "yt_dlp",
        "--ignore-config",
        "--no-cache-dir",
        "--no-warnings",
        "--skip-download",
        "--dump-single-json",
        "--no-playlist",
        "--socket-timeout",
        "20",
        "--retries",
        "1",
        "--fragment-retries",
        "1",
        url,
    ]
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=75,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, "timeout", "Tiempo de espera agotado"

    if result.returncode == 0 and result.stdout.strip():
        return True, "ok", "Metadatos obtenidos"

    lines = [line.strip() for line in result.stderr.splitlines() if line.strip()]
    detail = lines[-1] if lines else f"yt-dlp terminó con código {result.returncode}"
    if len(detail) > 400:
        detail = f"{detail[:400]}…"
    lower = detail.lower()
    if any(term in lower for term in ("ip address is blocked", "your ip may be blocked", "http error 403")):
        category = "blocked"
    elif any(term in lower for term in ("authentication is required", "only available for registered users", "only works when logged-in", "sign in to confirm")):
        category = "restricted"
    elif any(term in lower for term in ("video is unavailable", "video unavailable", "video has been removed")):
        category = "unavailable"
    else:
        category = "error"
    return False, category, detail


def main() -> int:
    results: list[tuple[str, bool, str, str]] = []
    for name, url in PLATFORMS.items():
        ok, category, detail = check_platform(name, url)
        results.append((name, ok, category, detail))
        print(f"{'OK' if ok else 'FAIL'} {name}: {detail}")

    failed = [item for item in results if not item[1]]
    report = [
        "# RitaDown · monitor de plataformas",
        "<!-- platform-status: " + ",".join(f"{name}={category}" for name, _, category, _ in results) + " -->",
        "",
        "Comprobación automática con `yt-dlp --skip-download` sobre enlaces públicos de referencia.",
        "",
        "| Plataforma | Estado | Detalle |",
        "| --- | --- | --- |",
    ]
    labels = {"ok": "✅ Metadatos", "blocked": "⚠️ Posible bloqueo de IP", "restricted": "⚠️ Acceso restringido", "unavailable": "⚠️ Enlace no disponible", "timeout": "⚠️ Tiempo agotado", "error": "❌ Error de extracción"}
    for name, ok, category, detail in results:
        safe_detail = detail.replace("|", "\\|").replace("\n", " ")
        report.append(f"| {name} | {labels[category]} | {safe_detail} |")
    report += [
        "",
        f"Resultado: **{len(results) - len(failed)}/{len(results)} enlaces con metadatos accesibles**.",
        "",
        "La prueba no descarga el contenido. Las categorías son orientativas: un fallo puede deberse al enlace, la red del runner, la plataforma o `yt-dlp`.",
    ]
    REPORT_PATH.write_text("\n".join(report) + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
