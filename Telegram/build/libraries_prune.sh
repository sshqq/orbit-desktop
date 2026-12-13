#!/usr/bin/env bash
# This file is part of Telegram Desktop,
# the official desktop application for the Telegram messaging service.
#
# For license and copyright information please follow this link:
# https://github.com/telegramdesktop/tdesktop/blob/master/LEGAL

# tdesktop_rust rebuilds from the cached checkouts, so keep their sources, zero-byte .rs modules included.
cd "$1" || exit
shift
sources=( '(' -path './tlottie/*' -o -path './tmath/*' -o -path './tmarkdown/*' ')' ! -path '*/target/*' ! -path '*/.git/*' )
find . '(' '(' ! '(' "$@" -o '(' "${sources[@]}" ')' ')' -type f ')' -o '(' -empty ! '(' -type f "${sources[@]}" ')' ')' ')' -delete
