#!/bin/sh
# Private Eingaben außerhalb des Checkouts halten.
set -eu
umask 077
here=$(CDPATH= cd -- "$(dirname "$0")" && pwd -P)
if [ "$#" -ne 2 ]; then
  echo 'Aufruf: sh m1-start.sh /Pfad/zum/Paket.zip SHA256-aus-der-Übergabe' >&2
  exit 2
fi
package=$1
expected=$2
case "$package" in /*) ;; *) package="$PWD/$package";; esac
actual=$(/usr/bin/shasum -a 256 "$package" | cut -d' ' -f1)
[ -n "$expected" ] && [ "$actual" = "$expected" ] || { echo "Paketprüfung fehlgeschlagen" >&2; exit 1; }
scratch=$(mktemp -d "$(dirname "$package")/.m1-check.XXXXXXXX")
trap 'rm -rf "$scratch"' EXIT
export TMPDIR="$scratch"
/usr/bin/unzip -q "$package" -d "$scratch"
installer="$scratch/Instagram-M1-Mit-Daten/Installieren.command"
/bin/sh "$installer" --check
if [ "${CHECK_ONLY:-0}" = 1 ]; then exit 0; fi
/bin/sh "$installer"
/bin/sh "$here/m1-claude/einrichten.sh"
/usr/bin/python3 -I -B "$here/m1-claude/m1_check.py"
