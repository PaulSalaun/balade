# Cloud smoke test report

| Step | Worked | Detail |
|---|---|---|
| 1. pip install edge-tts | yes | exit 0, edge-tts 7.4.2 |
| 2. edge-tts French speech | no | exit 1; SSLCertVerificationError: certificate verify failed: self-signed certificate in certificate chain (speech.platform.bing.com:443). Same result with SSL_CERT_FILE=/root/.ccr/ca-bundle.crt. Output was a 0-byte test.mp3 (not committed) |
| 3a. WebSearch | yes | Available. Fact: the waggle dance is a figure-eight dance honeybees use to share food location; run duration encodes distance, angle relative to gravity (sun) encodes direction. Source: https://en.wikipedia.org/wiki/Waggle_dance |
| 3b. WebFetch on that URL | no | getaddrinfo ENOTFOUND en.wikipedia.org (host not in allowed network domains) |
| 4a. python3 --version | yes | Python 3.13.18 |
| 4b. ffmpeg | yes | ffmpeg version 6.1.1-3ubuntu5 |
| 4c. curl -sI api.github.com | yes | HTTP/1.1 200 Connection Established (proxy tunnel) |
| 4d. curl -sI speech.platform.bing.com | partial | HTTP/1.1 200 Connection Established (tunnel opens, but TLS verification fails in step 2: proxy MITM cert not trusted by Python/aiohttp) |

Wall-clock duration: about 22 seconds (up to report writing).
