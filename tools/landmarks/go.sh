#!/bin/bash
# go.sh ids... : build, then the contact sheets
cd /d/rally/Getaway; P=/d/rally/geo/.venv/Scripts/python.exe; $P tools/landmarks/build.py "$@" && $P tools/landmarks/sheet.py "$@"
