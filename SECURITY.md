# Security

The plugin runs local scripts and installs Python packages into `~/.motion-video/venv`.
It doesn't send your files anywhere. HyperFrames, Kokoro and transcription run locally.
It downloads only these: the HyperFrames CLI from npm, the voice packages from PyPI, the
models HyperFrames fetches on first use, GSAP from jsDelivr, fonts from Google Fonts, and,
when you ask for them, archival clips and music from the Internet Archive, public-domain
images from the approved libraries through Openverse, and NASA images and video.

The optional Envato connector sends your search words to Envato and gets links back. It
downloads nothing. You license and download Envato files on Envato's site.

To report a vulnerability, use
[GitHub's private vulnerability reporting](https://github.com/Hypelocal-Dev/motion-video-skills/security/advisories/new)
rather than a public issue. You'll get a reply within a week.
