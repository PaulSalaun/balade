# Cloud smoke test 2

| Step | Worked | Detail |
|---|---|---|
| 1. `pip install edge-tts` | yes | Exit 0, edge-tts 7.4.2 installed. |
| 2. Append proxy CA to certifi bundle | yes | Exit 0. |
| 3. Short generation (fr-FR-HenriNeural) | yes | Exit 0, `smoke/test.mp3` is 61,632 bytes, 10.27 s of audio. No SSL error. |
| 4. Long generation (~2,500 characters) | yes | `/tmp/long.txt` is 2,572 bytes (a few accented characters count as 2 bytes each). Audio is 129.1 s (774,576 bytes). Wall-clock 10.0 s (user 0.26 s). `long.mp3` not committed. |
| 5. Report written | yes | This file. |
| 6. Commit and push to `main` | see commit | Commit `Cloud smoke test 2`. |

Conclusion: appending the sandbox proxy CA to certifi's bundle fixes the SSLCertVerificationError for edge-tts.
