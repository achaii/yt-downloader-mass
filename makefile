run:
	python downloader.py --no-json

mp3-only:
	python downloader.py --only-mp3

.PHONY: run mp3-only