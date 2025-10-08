# Makefile for Prefr
#
# This file is part of the XSS workshop

# Copyright (C) 2025 Peter Mosmans [Go Forward]
# SPDX-License-Identifier: GPL-3.0-or-later

SHELL := /bin/bash  # Enforce Bash as Makefile shell, as that makes it easier to script
include variables.mk
DEBUGFLAGS=--verbose
RSYNC=rsync


# Use nice colors in the terminal output
COL_BLUE=\033[1;34m
COL_BOLD=\033[1m
COL_GREEN=\033[32m
COL_RED=\033[0;31m
COL_RESET=\033[0m
COL_YELLOW=\033[0;33m

# Help first: This will be the default target
help: # Display useful commands
	@grep '^[^.#]\+:\s\+.*#' Makefile | \
	sed "s/\(.\+\):\s*\(.*\) #\s*\(.*\)/`echo -e "${COL_YELLOW}"`\1	`echo -e "${COL_RESET}"`\3/" | \
	expand -t25

deploy: # Deploy the code to a server
	@$(RSYNC) --delete --exclude "#*" --exclude ".git" --exclude ".*" --recursive $(DEBUGFLAGS) . $(SERVER):$(DEPLOY)

image: # Build an image
	@docker build -t $(IMAGE) .

start: # Start the server
	@docker-compose up --detach

stop: # Stop the server
	@docker-compose down
