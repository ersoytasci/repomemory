.PHONY: build scan scan-here shell version

IMAGE ?= repomemory:0.3.0

build:
	docker compose build

# make scan REPO=/path/to/your-app
scan: build
	REPO_PATH="$(or $(REPO),.)" docker compose run --rm repomemory scan /workspace

scan-here: build
	docker compose run --rm repomemory scan /workspace

shell: build
	docker compose run --rm --entrypoint bash repomemory -lc "repomemory version && exec bash"

version: build
	docker compose run --rm repomemory version
