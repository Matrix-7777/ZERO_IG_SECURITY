# ZERO CREDENTIAL LAB V2 — Android (Kivy)

Kivy wrapper for the uploaded Termux Python script.

Preserved logic and behavior:
- Same WORDS and SYMBOLS lists and `secrets`-based username/password generators.
- Same defaults: 1000 records, password length 20, progress interval 100.
- Same input limits: records 1..1,000,000; password length 12..128; interval 1..10,000.
- Same CSV/TXT/Both selection, default filename, CSV headings, TXT header and encodings.
- Same batch generation, flush behavior, progress/rate reporting, and safe stop after the active batch.

UI replaces terminal input/print. Output files are saved in the app-private `documents` folder; the full paths are shown after generation. No internet permission or Instagram connection is included.

## Build APK from a phone with GitHub Actions
1. Create a GitHub repository and upload all project files, including `.github/workflows/build-apk.yml`.
2. Open the repository's Actions tab.
3. Run **Build ZERO Credential Lab APK**.
4. When it finishes, download the `ZERO-CREDENTIAL-LAB-debug-apk` artifact.
5. Extract the artifact and install the APK.

## Local Linux build
Install Java, Android SDK/NDK, Python, then run:
`pip install buildozer 'cython<3'`
`buildozer android debug`

Synthetic local test data only. Never use real account credentials.
